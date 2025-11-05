# Installation Fix for Python 3.13

## Issue
You're encountering an error because pandas 2.1.4 is trying to build from source and requires a C compiler. This happens on Python 3.13 because older pandas versions don't have pre-built wheels.

## Solution Options

### Option 1: Install Pre-built Wheels (Recommended)

Run these commands one at a time:

```bash
pip install --upgrade pip
pip install numpy pandas sqlalchemy
pip install python-Levenshtein fuzzywuzzy thefuzz
pip install usaddress pycountry python-dotenv
```

### Option 2: Use Updated Requirements

The requirements.txt has been updated. Try:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Option 3: Install Without Building (Fastest)

Install packages individually with wheel support:

```bash
pip install --only-binary :all: pandas numpy sqlalchemy
pip install python-Levenshtein fuzzywuzzy thefuzz usaddress pycountry python-dotenv
```

### Option 4: Use Conda (Alternative)

If you have conda installed:

```bash
conda install pandas sqlalchemy numpy
pip install python-Levenshtein fuzzywuzzy thefuzz usaddress pycountry python-dotenv
```

## Verification

After installation, verify:

```bash
python -c "import pandas, sqlalchemy, fuzzywuzzy; print('All dependencies installed!')"
```

## If Still Having Issues

Try installing with specific versions that have pre-built wheels:

```bash
pip install pandas==2.2.2 numpy==2.1.0 sqlalchemy==2.0.36
pip install python-Levenshtein==0.23.0 fuzzywuzzy==0.18.0 thefuzz==0.19.0
pip install usaddress==0.5.10 pycountry==24.6.11 python-dotenv==1.0.1
```

