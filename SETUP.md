# Quick Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Git (for cloning)

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/[your-username]/crypto-flow-analysis.git
cd crypto-flow-analysis
```

### 2. Create Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Paths

Open `config.py` and update the data paths to match your system:

```python
# Change this line
BASE_DATA_PATH = Path.home() / "Library/CloudStorage/OneDrive-Persönlich/nova/Thesis/Data"

# To your actual path, e.g.:
BASE_DATA_PATH = Path("/path/to/your/data/folder")
```

### 5. Verify Setup

Run a quick test:

```bash
python -c "import pandas; import pyfixest; import wildboottest; print('All packages imported successfully!')"
```

## First Run

### Test with Small Dataset

For your first run, it's recommended to use fewer bootstrap iterations:

```python
# In run_base_model.py, modify main():
model = run_base_analysis(
    percentile=0.01,
    run_bootstrap=True,
    bootstrap_iterations=999  # Start with 999 instead of 99999
)
```

Then run:

```bash
python run_base_model.py
```

### Expected Output

You should see:
1. Data loading messages
2. Preprocessing statistics
3. Model estimation output
4. Bootstrap progress (if enabled)
5. File save confirmations

Output files will be in:
- `[BASE_DATA_PATH]/results/Smal_Panel_crv1/`
- `[BASE_DATA_PATH]/plots/Smal_Panel_crv1/`

## Common Issues

### ImportError: No module named 'pyfixest'

**Solution:**
```bash
pip install pyfixest
```

### FileNotFoundError: Data file not found

**Solution:** Check that:
1. Data path in `config.py` is correct
2. CSV files exist at specified locations
3. You have read permissions

### Memory Error during bootstrap

**Solution:** Reduce bootstrap iterations:
```python
bootstrap_iterations=9999  # or 999 for testing
```

### Encoding issues (macOS)

The original code has "Persönlich" which might cause issues. Update `config.py`:

```python
# Replace special characters or use raw strings
BASE_DATA_PATH = Path("/Users/janehrlinspiel/Library/CloudStorage/OneDrive-Personal/nova/Thesis/Data")
```

## Verifying Results

After a successful run, check:

1. **Coefficient file exists:**
   ```bash
   ls [output_path]/results/coefficients_*.csv
   ```

2. **Plot was generated:**
   ```bash
   ls [output_path]/plots/residuals_*.png
   ```

3. **Bootstrap completed** (if enabled):
   ```bash
   ls [output_path]/results/bootstrap_*.csv
   ```

## Next Steps

Once setup is complete:

1. Review the README.md for detailed documentation
2. Explore different model specifications
3. Customize parameters in `config.py`
4. Run sensitivity analyses

## Getting Help

If you encounter issues:

1. Check the error message carefully
2. Review the Troubleshooting section in README.md
3. Ensure all paths in `config.py` are correct
4. Try with a smaller dataset first
5. Open an issue on GitHub with:
   - Error message
   - Python version (`python --version`)
   - Package versions (`pip list`)
   - Operating system

## Performance Tips

For faster development:

1. **Use fewer bootstrap iterations during testing:**
   ```python
   bootstrap_iterations=99  # Very fast for testing
   ```

2. **Process one percentile at a time:**
   ```python
   # Comment out run_sensitivity_analysis()
   # Use single run instead
   ```

3. **Skip bootstrap initially:**
   ```python
   run_bootstrap=False  # Quick analytical inference only
   ```

4. **Use smaller sample for testing:**
   ```python
   # Add to preprocessing in utils.py
   df = df.sample(frac=0.1, random_state=42)  # 10% sample
   ```
