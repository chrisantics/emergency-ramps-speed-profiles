# Speed profiles for entry speeds on emergency escape ramps

Academic work on the calculation of entry speeds to emergency braking ramps for
heavy vehicles, in relation to the Mexican regulation.

Five ramps are compared using five formulations: Rakha's tractive-force model
(at two gross vehicular weights, 16 t and 27.5 t) and three closed-form
energy-balance equations (Eq. 5, 6 and 7). For each ramp, three operating speeds
are used as initial conditions.

## Contents

```
data/
  speed_profiles_long.csv             Full speed profiles in long format (one row per point)
  ramp_geometry.csv                   Geometry of the five ramps and operating speeds
  speed_profiles_summary.csv          Final speeds per ramp, model and initial speed
  rakha_calculations_Cadengo2022.xlsx Traceable calculation workbook with embedded formulas
code/
  generar_figuras.py                  Generates the speed-profile figures (Fig. 10-19)
figures/                              Figures produced by the script
entry_speed_models/                   Entry-speed calculations of the revised manuscript (see its README)
```

## Data structure

`speed_profiles_long.csv` (main file, long format):

| Column | Description |
|---|---|
| `ramp` | Ramp identifier |
| `grade_pct` | Average grade (%) |
| `length_m` | Length of the descending segment (m) |
| `model` | Formulation: `Rakha_16t`, `Rakha_27.5t`, `Eq5`, `Eq6`, `Eq7` |
| `V0_kmh` | Initial operating speed (km/h) |
| `distance_m` | Distance travelled along the descent (m) |
| `speed_kmh` | Computed speed at that point (km/h) |

Any subset is obtained by filtering, for example all rows for one ramp or one model.

## Calculation workbook

`rakha_calculations_Cadengo2022.xlsx` reproduces every value through embedded,
editable formulas: the Rakha model integrated with an inverse-step scheme and the
three energy-balance equations evaluated in closed form. Editing the geometry
cells (grade, length) recomputes all results, so the workbook can be used to
audit how each speed was obtained.

## Requirements

- Python 3.9 or later
- pandas
- matplotlib

Installation:

```
pip install -r requirements.txt
```

## Usage

From the `code/` folder:

```
python generar_figuras.py
```

Figures are saved in the `figures/` folder. Each figure includes the 140 km/h
reference line and the legend in a band below the horizontal axis.

## License

Released under the MIT License (see `LICENSE`).
