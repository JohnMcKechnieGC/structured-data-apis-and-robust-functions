# Python for Data Engineering: worked notebook demos

These 15 numbered notebooks accompany **Python for Data Engineering – Structured Data, APIs and Robust Functions**. They start with reading JSON and CSV data and build up to a program that checks and combines weather data. Each notebook includes explanations, runnable examples, checks of the results, and a short activity.

## Open and run the notebooks in VS Code

### 1. Download the whole project

Download the project from GitHub. If you download a ZIP file, extract it first. Keep the notebooks, Python files and `data` folder together: downloading a notebook on its own will leave out files that it needs.

In VS Code, choose **File > Open Folder** and open the folder containing this README, the numbered notebooks and the `data` folder. The files should appear in the Explorer panel on the left.

### 2. Prepare Python

You need Python 3.10 or later and the **Python** and **Jupyter** extensions from Microsoft in VS Code. Extensions add features to VS Code; the Jupyter extension lets it open and run `.ipynb` notebook files.

Choose **Terminal > New Terminal**. A terminal lets you type commands. Run the following commands one at a time in the project folder. These are terminal commands, not notebook code cells.

On Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If Windows does not recognise `python`, try `py -m venv .venv` for the first command.

On macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The first command creates `.venv`, a folder containing a separate Python environment for this project. An environment keeps the project's installed packages together. Skip that command if you have already created this environment. The second command installs the packages listed in `requirements.txt`.

`pandas` provides the table-handling tools used in notebook 06. `ipykernel` lets VS Code run Python notebook cells. The other examples use modules included with Python, called the **standard library**.

### 3. Select Python and run a notebook

Open `01_reading_json_from_a_string.ipynb`. Use the **Select Kernel** control at the top right of the notebook and select the Python environment in `.venv`. If VS Code shows **Python Environments** first, choose it to find `.venv`. A **kernel** is the running Python process that executes the notebook's code and remembers its variables.

A notebook contains two types of cell: **Markdown cells** display explanations, while **code cells** run Python. Read from the top, running each code cell with its play button or **Shift+Enter**. Use **Run All** to run every code cell in order. Results appear below the code cells. These controls are described in the [official VS Code notebook guide](https://code.visualstudio.com/docs/datascience/jupyter-notebooks).

Work through the notebooks in numerical order to build your understanding. Each notebook can also run on its own: it does not depend on files created by an earlier notebook. A line starting with `assert` checks a result. A failed check raises `AssertionError`; a successful check usually displays nothing.

The kernel remembers earlier work. To start again with no stored variables, use **Restart**, then **Run All**. Do this after changing one of the supplied `.py` files so Python reads the updated functions. For help choosing an environment, see the [VS Code environment guide](https://code.visualstudio.com/docs/python/environments).

### If something goes wrong

| Problem | What to check |
|---|---|
| You can only preview the notebook on GitHub | Download and extract the whole project, then open it in VS Code. |
| There is no Python kernel to select | Install Python and Microsoft's Python and Jupyter extensions; create `.venv` using the commands above. |
| `ModuleNotFoundError`, such as no module named `pandas` | Run the package-install command above and select the same `.venv` environment as the notebook kernel. |
| Python cannot find `data/input` or a supplied `.py` file | Open the whole project folder in VS Code. The numbered notebooks must stay beside the `data` folder and the supplied Python files. |
| `NameError` after running a later cell | Run the earlier code cells first, or choose Restart followed by Run All. |

Some examples deliberately try invalid data and then handle the resulting error. Messages such as "Expected decoding error" or "Rejected" are part of those demonstrations.

## Notebook order and tutorial coverage

| Notebook | Tutorial | Main ideas |
|---|---|---|
| [01 Reading JSON from a string](01_reading_json_from_a_string.ipynb) | 1–2; Exercise 1 | Structured data, JSON/Python types, loads/dumps, basic processing |
| [02 Navigating nested JSON](02_navigating_nested_json.ipynb) | 3 | Dictionaries, arrays, nested access, missing/null/zero |
| [03 JSON files and flattening](03_reading_writing_and_flattening_json.ipynb) | 4; Exercise 2 | Paths, with, load/dump, nested loops, empty readings, flattening |
| [04 File encodings](04_understanding_file_encodings.ipynb) | 5; Exercise 3 | How bytes become text; UTF-8, Windows-1252 and encoding markers |
| [05 Standard-library CSV](05_reading_and_writing_csv.ipynb) | 6; Exercise 4 | reader, DictReader, types, streaming, filtering, DictWriter |
| [06 CSV with pandas](06_csv_analysis_with_pandas.ipynb) | 7; Exercise 5 | DataFrames, dtype, missing values, filtering, grouping, exports |
| [07 Current weather API](07_retrieving_and_storing_api_data.ipynb) | 8.1–8.8; Exercise 6 | Requesting weather data, reading a response, checking units and saving files |
| [08 Hourly API arrays](08_processing_hourly_api_arrays.ipynb) | 8.9; Exercise 6 | Parallel arrays, strict zip, validation, summaries, CSV |
| [09 Reusable functions](09_reusable_functions_type_hints_and_docstrings.ipynb) | 9–11; Exercises 7–8 | Parameters, return values, responsibility, hints, docstrings |
| [10 Exceptions](10_handling_exceptions.ipynb) | 12; Exercise 9 | try/except/else/finally, reporting errors and closing files |
| [11 Numerical validation](11_validating_and_converting_measurements.ipynb) | 13–14; Exercise 10 | Type/range checks, bool trap, NaN/inf, conversion, raise, data quality |
| [12 CSV validation pipeline](12_validating_csv_and_quarantining_records.ipynb) | 14–15; Exercise 11 | Required columns, valid dates, and keeping accepted and rejected records |
| [13 Robust weather API](13_robust_api_retrieval_and_validation.ipynb) | 16; Exercise 12 | Coordinate checks, response checks, error handling, retry decisions |
| [14 Automated tests](14_testing_reusable_functions.ipynb) | 17; Exercise 13 | Checking functions with unittest, including errors and simulated network responses |
| [15 Complete ingestion pipeline](15_complete_weather_ingestion_pipeline.ipynb) | 18 | Combining sources, recording where data came from, and rejecting duplicates |

## Files and folders

```text
data/
  input/
    weather_stations.json             # nested station network; 4 readings
    weather_readings.csv              # 8 clean observations
    weather_readings_dirty.csv        # 9 observations, including 6 invalid
    weather_readings_extended.csv     # 16 observations, including 11 invalid
    sample_api_response.json          # fictional current weather
    sample_hourly_response.json       # fictional 24-hour response
    broken.json                      # intentionally invalid JSON
    encodings/
      legacy_cp1252.txt
      unicode_utf8.txt
      unicode_utf8_bom.txt
  output/
    03_json/ ... 15_ingestion/         # generated by the relevant notebook
```

`data/input` holds the supplied example files. `data/output` holds files created by the notebooks; its numbered subfolders show which notebook created each file. Output folders are created automatically. Running an export cell again replaces its earlier output.

Keep the original input files unchanged while experimenting. Make copies in an output folder when an activity asks you to introduce an error. An **export** is simply data saved to a file for later use.

The supplied `.py` files hold functions that other files can use with `import`. A Python file used this way is called a **module**. The modules are [weather_validation.py](weather_validation.py), [weather_pipeline.py](weather_pipeline.py), [robust_weather_api.py](robust_weather_api.py) and [ingestion_pipeline.py](ingestion_pipeline.py). Notebooks 11–13 show the individual functions in code cells; notebook 15 uses them together. [test_weather_demos.py](test_weather_demos.py) contains the collection of automated tests run by notebook 14.

## Expected results

| Demo | Expected default result |
|---|---|
| 03 | Newcastle mean 12.80°C; Morpeth 12.10°C; Hexham has no readings; 4 flattened rows |
| 05 / 06 | 8 readings; mean temperature 12.54°C; 3 rows with humidity >= 80%; 3 rows warmer than 13°C |
| 07 / 13 | Fictional sample: 2026-12-02T00:15:00Z, 10°C, 86%, 19.8 km/h |
| 08 | 24 hourly records; unequal arrays rejected |
| 12, original dirty CSV | 3 accepted, 6 rejected |
| 12, extended CSV | 5 accepted, 11 rejected; rejection rate 68.75%; accepted mean 13.66°C |
| 15, default combined run | 6 accepted, 11 rejected; mean temperature 13.05°C |
| 15, invalid API example | 5 accepted, 12 rejected |

The tutorial's displayed JSON sample and its later printed results use different example weather values. These notebooks consistently use the JSON sample: 10°C, 86% and 19.8 km/h. All supplied API values are made up for practice. The combined mean uses accepted rows from different places and times; it demonstrates a calculation rather than describing regional weather.

## Offline and live API use

All notebooks use local files by default, so you can work without internet access after completing setup. In notebooks 07, 13 or 15, change `USE_LIVE_API = False` to `USE_LIVE_API = True` to request current Newcastle weather from the internet. Notebook 07 reports a failed request and then uses the practice sample. Notebook 13 reports a failure; notebook 15 records it with the rejected data. Live weather values will differ from the supplied sample.

The API examples use the options described in the [official Open-Meteo forecast documentation](https://open-meteo.com/en/docs). They request Celsius, km/h and GMT, a time zone with no summer clock change. The code checks the response's units and time information before accepting it. Practise processing the saved samples to avoid making repeated internet requests.

## Validation and practical limits

Notebook 14 runs automated tests that check both successful results and expected errors. Some tests use a **mock**, a stand-in for a network request, to return a chosen response or error without using the internet. Other tests check the final output files and confirm that running the same inputs again produces the same results. Tests create their own example files in temporary folders, which are removed afterwards.

These examples use small datasets that fit in the computer's memory. Each output file is written separately, so a writing error could leave only some files updated. The numerical limits are rules for this exercise: a value inside an allowed range can still be inaccurate. Optional activities include recording progress in a log, handling larger files a row at a time, and saving records in a database.
