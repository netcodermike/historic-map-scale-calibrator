# Historic Map Scale Calibrator

Estimate a historic map's distance scale from landmark baselines and inspect residuals before trusting the same scale across the sheet.

![Sample run from Historic Map Scale Calibrator](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

Enter each landmark pair's two endpoints in the same map coordinate system, in millimetres, and an independent straight-line ground distance in metres. A through-origin least-squares fit estimates one scale. Residuals are observed ground distance minus predicted distance. Large residuals can motivate checking for local distortions, scan stretching, or input errors.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check verifies the bundled scenario and confirms that an invalid input returns an error.

## Report field `largest_error_m`

Report the largest absolute calibration residual in metres, rounded to three decimals. JSON input supports UTF-8 with or without a byte order mark.
