# Where Are Nigeria's Roads Most Deadly?

A one-page dashboard about reported road traffic crashes in Nigeria's 36 states and the
FCT, from Q4 2020 to Q1 2024. It was built for the DeepTech_Ready / 3MTT "Festivity With
Data" challenge, in the area of Data Analysis and Visualization.

**Live dashboard:** [nigeria-road-crashes.streamlit.app](https://nigeria-road-crashes.streamlit.app)

## The problem

Between Q4 2020 and Q1 2024, 21,031 people were reported killed on Nigeria's roads.
Counting crashes alone does not show where they are most deadly. This dashboard asks:

1. How have reported crashes changed over time?
2. Which states record the most deaths?
3. Which states have the most deaths per 100 crashes?
4. Do states with more crashes also have more deaths?

## Key findings

These use all states and all quarters.

1. **Reported crashes fell more than deaths.** From Q1 2021 to Q1 2024, crashes fell by 19%
   (3,301 to 2,662), but deaths fell by only 12% (1,668 to 1,471).
2. **Kaduna recorded the most deaths.** 2,242 people were killed there, about 11% of all the
   deaths reported in the country. Ogun (1,400) and Niger (1,356) came next.
3. **More crashes usually means more deaths, but not always.** The two tend to rise together
   (correlation 0.75). Yet FCT, with the most crashes (4,852), had 22.4 deaths per 100
   crashes, compared with 104.8 in Sokoto.

| All states, all quarters | Total |
|---|---|
| Reported crashes | 43,262 |
| People injured | 127,237 |
| People killed | 21,031 |
| Deaths per 100 crashes | 48.6 |

## Data source

- **Dataset:** [Nigerian Traffic Crashes (2020-2024)](https://www.kaggle.com/datasets/akinniyiakinwande/nigerian-traffic-crashes-2020-2024), Kaggle
- **Author:** Akinniyi Akinwande
- **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Contents:** 518 rows and 11 columns. Each row is one state in one quarter.

The CSV file in this repository is the original and has not been changed.

## Method

1. **Check the data.** The row count, totals, missing values and duplicates were checked
   before anything was built.
2. **Put the quarters in time order,** because alphabetical order would mix up the years.
3. **Calculate the rate from totals:** deaths per 100 crashes = total deaths / total crashes
   x 100. Quarterly rates are never averaged, because that would give a quarter with few
   crashes the same weight as a quarter with many.
4. **Keep the key findings separate from the filters.** They always use the full dataset.

## Data problems

The crash, injury and death figures have no missing values and no duplicate rows. Some other
columns have problems. They are not used in any chart, and no attempt was made to correct them.

- **Speeding (`SPV`) and fatigue (`FTQ`) may be swapped, from Q3 2021 to Q3 2022.** In Q3 2021,
  speeding drops from 2,162 to 10 while fatigue jumps from 36 to 2,153. The pattern reverses in
  Q4 2022. This is suspected, not proven.
- **`Total_Vehicles_Involved` is clearly wrong in Q3 2022:** 221 vehicles for 3,412 crashes.
- **`Other_Factors` has 36 negative values,** all in Q3 2022. A count cannot be below zero.

## Limitations

- These are reported crashes only. Differences between states may reflect reporting, traffic
  or population, as well as road safety.
- 2020 and 2024 have only one quarter each, so they should not be compared as full years.
- A rate above 100 is possible, because one crash can kill several people. It may also mean
  that minor crashes are under-reported.
- The data shows patterns, not causes.

## Run it on your computer

You need [Python](https://www.python.org/downloads/). The project was tested with Python 3.12.

1. Download this repository and open a terminal in its folder.
2. Create a private environment for the project:

   ```
   python -m venv .venv
   ```

3. Turn it on. On Windows (PowerShell):

   ```
   .venv\Scripts\Activate.ps1
   ```

   On Mac or Linux:

   ```
   source .venv/bin/activate
   ```

4. Install the packages:

   ```
   pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```
   streamlit run app.py
   ```

It should open in your browser at `http://localhost:8501`.

## Files

| File | What it is |
|---|---|
| `app.py` | The dashboard |
| `Nigerian_Road_Traffic_Crashes_2020_2024.csv` | The original data |
| `requirements.txt` | The Python packages it needs |
| `.streamlit/config.toml` | The page colours |

## Credits

Built by Isah Abdulmalik, with help from Claude Code.
