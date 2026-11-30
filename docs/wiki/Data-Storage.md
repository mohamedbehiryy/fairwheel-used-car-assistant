# Data storage

All data is stored as CSV files, all models as joblib files.

## data/ (in git)

The data files of the pipeline, in the order they are made:

| File | Content | Rows | Made by |
|---|---|---|---|
| `original-data.csv` | the original Kaggle file, unchanged (see [Dataset](Dataset.md)) | 251,079 | - |
| `cleaned-data.csv` | the cleaned offers | 241,526 | `code_04_clean_data.py` |
| `labelled-data.csv` | the cleaned offers with a deal class, with the mileage and power bands | 161,145 | `code_06_create_label.py` |
| `transformed-data.csv` | the labelled offers plus `car_age`, `km_per_year` and `log_price`, and a column `split` (128,916 train, 32,229 test) | 161,145 | `code_07_features.py` |
| `fake-data.csv` | the generated (fake) offers, same columns as the training offers plus `is_fake` | 14,653 | `code_08_fake_data.py` |
| `augmented-data.csv` | the real training offers plus the fake offers (`is_fake`), the data the "with fake" models are trained on | 143,569 | `code_08_fake_data.py` |

The one-hot encoding and scaling are not stored as a file. They are done inside the scikit-learn pipeline and saved with the models.

The small files for the app:

| File | Content | Rows | Made by |
|---|---|---|---|
| `real-data-sample.csv` | a random sample of real training offers for the real-data page of the app | 5,000 | `code_11_app_data.py` |
| `car-options.csv` | every brand/model with at least 20 training offers and its typical year, mileage, power, fuel type and transmission (default values of the input widgets, model names for the chatbot) | 486 | `code_11_app_data.py` |
| `lookup-cars.csv.gz` | the cleaned real offers of these models with 8 columns, compressed, for the chatbot lookups (cheaper similar cars, normal mileage, average price) | 226,164 | `code_11_app_data.py` |
| `dataset-sizes.csv` | the number of real training, real test and fake cars, shown in the app | 3 | `code_11_app_data.py` |


## models/ (in git)

The four final models, saved by `code_10_tune_evaluate.py` with `joblib`. Each file contains the whole pipeline (encoding and model), so the app can give it a car directly.

| File | Model | Trained on | Size |
|---|---|---|---|
| `price_model_real.joblib` | price model (regression) | real data | 1.4 MB |
| `price_model_with_fake.joblib` | price model (regression) | real + fake data | 1.7 MB |
| `deal_model_real.joblib` | deal model (classification) | real data | 6.4 MB |
| `deal_model_with_fake.joblib` | deal model (classification) | real + fake data | 6.4 MB |

## docs/ (in git)

- `docs/eda/`: the charts of the exploratory analysis (`code_05_eda.py`)
- `docs/models/`: the model results as CSV files and two charts (`code_09_train_models.py`, `code_10_tune_evaluate.py`), see [Models](Models.md)
