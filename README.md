# District-Level Socioeconomic Characteristics as Predictors of Internal Migration in Taiwan

## Overview

This Big Data Analytics and Machine Learning final project at National Tsing Hua University studies population change across **368 townships and districts in Taiwan**, modeling net migration (social growth) and natural population growth separately using demographic and socioeconomic data from **2016–2023**.

The central finding is a difference in predictability: natural growth is captured well by local historical trends, while migration remains difficult to predict in the held-out year. The project combines data preparation, model comparison, and SHAP analysis to examine these contrasting patterns.

## Methods

The study assembles **2,944 township-year observations** from SEGIS, with socioeconomic variables covering income, consumption, housing, industry, education, medical facilities, and social welfare. Data preparation standardizes encodings, administrative identifiers, years, and place names, and constructs housing-price and log-transformed economic indicators.

Township fixed effects and township-specific linear trends serve as baselines. Random Forest and Histogram Gradient Boosting (HistGBDT) use socioeconomic predictors, with imputed and unimputed configurations compared. Expanding training windows validate on **2020, 2021, and 2022**; models trained on 2016–2022 are tested on **2023**. SHAP analysis is applied to natural-growth predictions.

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

**Feature interpretation (presentation version):** the SHAP analysis ranks industry, elementary-school education, junior-high-school education, income, and medical facilities as the five most important feature groups for natural-growth predictions. The presentation limits this interpretation to natural growth because migration prediction is too weak to support a meaningful feature interpretation. These rankings refer to the presentation version, rather than a new SHAP analysis of the final pipeline models.

**Interpretation limit:** the presentation discusses short-term changes in employment opportunities, housing supply, transport infrastructure, and local policy as possible factors missing from the annual township data. Their role in the weak migration predictions remains a proposed explanation to investigate.

**Version note:** these final statistics differ from those shown in the [project presentation](https://canva.link/o5mf29ntrjlospm), which provides the research background, feature interpretation, and discussion of the study.

## Getting Started

Use Python 3.11. From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas scikit-learn
python scripts/extract_75_variable_panel_from_raw.py
python scripts/run_five_model_pipeline_from_75_panel.py
```

Outputs are written to `panel_data/`. See the [complete workflow and plotting instructions](docs/project-documentation.md#getting-started) for the remaining steps.

## Documentation

- **Complete workflow:** [environment setup and model execution](docs/project-documentation.md#getting-started).
- **Scripts and outputs:** [script purposes, directory guide, and expected files](docs/project-documentation.md#scripts-and-outputs).
- **Figure generation:** [plotting commands and additional dependencies](docs/project-documentation.md#additional-figure-commands).
- **Core implementation:** [panel construction](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/scripts/extract_75_variable_panel_from_raw.py) and [model evaluation](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/scripts/run_five_model_pipeline_from_75_panel.py).

## Resources

- **Full report:** [Overleaf source package](https://github.com/TienEnChang/NTHU-1142-MachineLearning/blob/master/BDML_G8_Overleaf_Project.zip), including the research background, data discussion, and team contributions.
- **Research data:** [raw inputs](https://github.com/TienEnChang/NTHU-1142-MachineLearning/tree/master/raw_data) and [prepared panel and final statistics](https://github.com/TienEnChang/NTHU-1142-MachineLearning/tree/master/panel_data).
- **Data source:** SEGIS, as described in the [project presentation](https://canva.link/o5mf29ntrjlospm).

Developed collaboratively by 張添恩, 范嘉尹, and 陳笖薰.
