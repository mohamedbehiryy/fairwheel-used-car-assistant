# Data Engineering

This page shows the order of the data steps. Each step is described on its own page (see the links below).

## Pipeline

```
data/original-data.csv                 251,079 offers
  -> code_04_clean_data.py (cleaning)
  -> data/cleaned-data.csv              241,526 offers
  -> code_06_create_label.py (deal class)
  -> data/labelled-data.csv             161,145 offers
  -> code_07_features.py (new attributes, 80/20 split)
  -> data/transformed-data.csv          161,145 offers (128,916 train, 32,229 test)
  -> code_08_fake_data.py (fake data from the training offers)
  -> data/fake-data.csv                  14,653 offers
     data/augmented-data.csv            143,569 offers (training offers + fake offers)
```

- `code_05_eda.py` reads `cleaned-data.csv` and saves the charts to `docs/eda/`.
- The original data is never changed. The scripts only read it.
- All these files are in git. The scripts rebuild them when they are run in this order. The files are described on [Data storage](Data-Storage.md).

## Pages

- [Data types and values](Data-Types-and-Values.md)
- [Visualization of the data](Data-Visualization.md)
- [Statistical analysis](Statistical-Analysis.md)
- [Duplicate values](Duplicate-Values.md)
- [Missing values](Missing-Values.md)
- [Outliers](Outliers.md)
- [Variables, features and target](Variables-and-Target.md)
- [Fake data](Fake-Data.md)
