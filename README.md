# Bill of Quantities Pipeline - Automated ETL for a Solar Power Plant BOQ from a CAD drawing

An airflow pipeline that checks for new ".dwg" files with structures, cables and trenches, waits for human-approval on the project name (checking if it's the correct file), converts the files to ".dxf", extracts spatial data, and generates na Excel output with the aggregated data.

This was created to replace the manual and slow process of someone opening a CAD drawing, counting and measuring every individual cable and structure by hand to fill in a BOQ spreadsheet.

## How it works

```mermaid
flowchart TD
    subgraph Watcher["BOQ_Watcher_DAG — hourly check"]
        A[Check input folder] --> B{New file?}
        B -->|No| Z[Wait for next check]
        Z -->|After 1h| A
    end

    subgraph Main["BOQ_DAG — one run per file"]
        D[Human approval gate] --> E["Convert .dwg to .dxf<br/>(ODAFileConverter + xvfb)"]
        E --> F["Extract entities<br/>(ezdxf: lines, circles, polylines, inserts)"]
        F --> G[Load entities into DuckDB]
        G --> H[Transform: structure counts]
        G --> I[Transform: cable lengths]
        H --> J[Write Excel report]
        I --> J
        J --> K[Copy report to output folder]
        K --> L[Mark file as processed]
    end

    B -->|Yes| C[Trigger BOQ_DAG]
    C --> D
```

Two DAGs are necessary because several new files can be added to the ".dwg" folder at once. The watcher DAG triggers the main DAG for each new file it found.

## Stack

- **Apache Airflow 3.1.1** — orchestration, human-in-the-loop approval, dynamic task mapping
- **DuckDB** — Database for the extracted data
- **ezdxf** — DXF entity parsing
- **ODAFileConverter** (+ xvfb-run) — headless convertion DWG to DXF on Linux
- **pandas / openpyxl** — transformations and Excel report generation
- **Docker Compose** — full multi-service deployment: Postgres and Airflow (scheduler, dag-processor, triggerer and api-server)
- **pytest** — unit tests and DAG structural tests, run in CI via GitHub Actions

## Running it

```bash
cp .env.example .env   # fill in your own secrets — see below
docker compose up
```

Airflow UI is at "localhost:8080". Drop any number of ".dwg" files in the configured input folder and the watcher DAG will pick them up on its next hourly run (or trigger "BOQ_DAG" manually with a "filename" conf for testing).

**Note:** ODAFileConverter is proprietary and its license doesn't permit redistribution, so it isn't included in this repo. You'll need to download it yourself and place it under "vendor/" — see "Dockerfile" for the expected filename.

**Secrets:** ".env" needs a Fernet key (data encryption for Airflow variables/connections), a JWT secret (inter-process encryption), and a webserver secret key (browser session signing). These needs to be three distinct values and all Airflow services need to share the *same* values for each one. ".env.example" documents each.

## Testing

```bash
pytest --cov=dags --cov-report=term-missing
```

- Unit tests cover the extraction and transformation logic in isolation (with a mocked subprocess calls and mocked DB connections); 
- DAG-level tests check structure (task dependencies and mapping configuration) via "DagBag";
- CI runs all of it on every push.

## Key challenges

- **Headless DWG conversion on Linux.** ODAFileConverter expects a display. Running it under "xvfb-run" got it further, but it still failed with missing-library errors. It needed several "libxcb-*" and font-config libraries that aren't installed by default on a minimal Linux image.
- **Files silently disappearing.** Early on, ".dxf" and Excel files written directly to a Windows-mounted path from WSL wouldn't be in their respective output folder. I couldn't pinpoint the exact cause of this bug, but it was fixed by doing all intermediate processing on the native Linux filesystem and only copying to Windows the final deliverable, with a size-check after the copy to confirm it landed intact.
- **Airflow 3 splits their processes into different names.** Scheduler, DAG processor, triggerer, and API server all run separately. That meant they needed to share three configuration points: a Fernet key, a JWT secret, and a webserver secret key.

## Known limitations

- The watcher checks hourly and the main DAG's pipeline can take longer than that to run (waiting on human approval, the actual runtime is fairly small). If a run for a project is still in progress when the watcher checks again, more than one triggered run for the same file will happen before it's marked as processed. "load_to_duckdb" overwrites rather than appends, so this doesn't corrupt data, but it's a known race condition I've chosen to accept because you can just Reject the second run on the HITL gate.
- CI runs tests on push; it does not build or publish the Docker image.
