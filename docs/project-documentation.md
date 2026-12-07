# Project Documentation for NTHU-1142-MachineLearning

This guide contains detailed methods, operating instructions, and reproduction notes moved out of the portfolio README. Research descriptions follow the linked presentation; Results uses the final saved pipeline statistics and notes the difference from the presentation. Execution instructions describe the current repository implementation.

[Return to the README](../README.md)

## Methods

The study assembles **2,944 township-year observations** from SEGIS data covering population, income, consumption, housing, industry, education, medical facilities, and social welfare. Data preparation harmonizes file encodings, administrative identifiers, place names, and calendar years, and constructs socioeconomic indicators such as annual housing prices and log-transformed income and consumption measures.

Natural growth measures births minus deaths relative to population; social growth measures in-migration minus out-migration relative to population. The feature dictionary groups socioeconomic predictors into 70 variables, alongside five population variables.

Five configurations are evaluated separately for each outcome:

1. Township-specific linear trends.
2. Township fixed effects.
3. Random Forest with imputed predictors.
4. Histogram Gradient Boosting without imputation.
5. Histogram Gradient Boosting with imputed predictors.

Evaluation uses expanding training windows to validate on 2020, 2021, and 2022, followed by a **2023 test set** trained on 2016–2022. R² is used to compare predictive performance. SHAP analysis examines which feature groups contribute to natural-growth predictions.

## Results

The final model statistics saved in [the pipeline output](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/panel_data/five_model_pipeline_from_75_panel.csv) give the following **2023 test-set R²** values:

| Configuration | Natural growth | Social growth |
| --- | ---: | ---: |
| Township-specific trend | **0.8698** | −1.4694 |
| Township fixed effects | 0.5539 | −0.1597 |
| Random Forest, imputed | 0.2075 | −0.1240 |
| HistGBDT, unimputed | 0.4218 | **−0.0320** |
| HistGBDT, imputed | 0.4943 | −0.2208 |

Township-specific trends perform best for natural growth; imputed HistGBDT is the strongest feature-based model. All five social-growth configurations have negative test R². Unimputed HistGBDT performs best among them, but migration prediction remains weak in the held-out year.

**Version note:** these final statistics differ from those shown in the [project presentation](https://canva.link/o5mf29ntrjlospm), which is retained for the research background and presentation of the study.

## Getting Started

Use Python 3.11 and run commands from the repository root:

```bash
git clone https://github.com/TienEnChang/NTHU-1142-MachineLearning.git
cd NTHU-1142-MachineLearning
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas scikit-learn matplotlib

python scripts/extract_75_variable_panel_from_raw.py
python scripts/run_five_model_pipeline_from_75_panel.py
python scripts/generate_plots.py
```

These commands rebuild the repository's 75-variable panel, evaluate both outcomes, and redraw its saved result figures. They update files under `panel_data/` and `figures/`; the model output is `panel_data/five_model_pipeline_from_75_panel.csv`.

The Results section uses the final saved pipeline statistics. The plotting workflow redraws the repository's model results and stored SHAP summaries; it does not recompute SHAP from a fitted model.

For additional exploratory figures, install `scipy`, `seaborn`, `geopandas`, and `requests`, then run the corresponding `generate_*` scripts. Geographic mapping uses the `include_groups` option available from [pandas 2.2](https://pandas.pydata.org/docs/whatsnew/v2.2.0.html) and downloads township boundaries from `ronnywang/twgeojson`, so it requires network access. Dependencies are currently unpinned.

## Resources

- [Panel extraction and data checks](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/panel_data/panel_region_year_2016_2023_75_variables_from_raw_report.md)
- [Current reconstruction settings and metrics](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/panel_data/five_model_pipeline_from_75_panel_report.md)
- [Analysis scripts](https://github.com/TienEnChang/NTHU-1142-MachineLearning/tree/master/scripts) and [figures](https://github.com/TienEnChang/NTHU-1142-MachineLearning/tree/master/figures)
- [Course report and Overleaf source package](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/BDML_G8_Overleaf_Project.zip), including the research background, data discussion, and team contributions
- [Raw data](https://github.com/TienEnChang/NTHU-1142-MachineLearning/tree/master/raw_data), assembled from SEGIS and the income, housing, and consumption datasets described in the report

Developed collaboratively by 張添恩, 范嘉尹, and 陳笖薰.

## Additional Figure Commands

After building the panel and running the models, install the plotting dependencies and generate the exploratory figures:

```bash
python -m pip install matplotlib scipy seaborn geopandas requests
python scripts/generate_plots.py
python scripts/generate_geographic_maps.py
python scripts/generate_growth_rate_violinplots.py
python scripts/generate_scatter_plot.py
python scripts/generate_correlation_heatmap.py
```

These commands generate the repository's figure revision, using the final saved metrics and embedded SHAP summaries. Geographic mapping requires network access and pandas 2.2 or later. Figures are saved under `figures/`.

## Scripts and Outputs

Run the extraction script before the model pipeline. Plotting reads the generated panel or model results.

| Script in `scripts/` | Purpose | Main output |
| --- | --- | --- |
| `extract_75_variable_panel_from_raw.py` | Assemble the panel and data checks | `panel_data/panel_region_year_2016_2023_75_variables_from_raw.csv` and its extraction report |
| `run_five_model_pipeline_from_75_panel.py` | Evaluate both targets | `panel_data/five_model_pipeline_from_75_panel.csv` and its model report |
| `generate_plots.py` | Draw model comparisons and the stored SHAP summary | Natural-growth, social-growth, and SHAP figures |
| `generate_geographic_maps.py` | Draw geographic distributions | `figures/eda_geographic_distribution.png` and `.pdf` |
| `generate_growth_rate_violinplots.py` | Draw annual distributions | `figures/eda_annual_distribution.png` and `.pdf` |
| `generate_scatter_plot.py` | Compare natural and social growth | `figures/eda_scatter.png` and `.pdf` |
| `generate_correlation_heatmap.py` | Draw block correlations | `figures/eda_correlation_heatmap.png` and `.pdf` |

`raw_data/` holds source data; `panel_data/` holds prepared data, metrics, and checks; `figures/` holds plots. The model pipeline writes its own CSV and report; it does not generate the separately stored `natural_and_social_growth_rate_metrics.csv`.

Core data and modeling dependencies are NumPy, pandas, and scikit-learn. Figure generation additionally uses Matplotlib, SciPy, seaborn, GeoPandas, and requests. The complete plotting sequence appears under [Additional Figure Commands](#additional-figure-commands).

## Original Project Notes

The [original root README](archive/README-original.md) from the initial review snapshot is preserved unchanged for historical reference. It may describe different experiment settings or older results; use the current README and the version notes here for the current summary.
