# Entry-speed models for emergency escape ramps — supplementary script

This folder contains the script and data used to compute the entry speeds reported in the manuscript *Entry-Speed Prediction for Emergency Escape Ramps: Comparing Mexican Regulation with Physics-Based Models for Long Descents*.

## Files

| File | Content |
|---|---|
| `entry_speed_models.py` | Implementation of Rakha's model in its operational form (Eq. 8), the energy-balance formulations (Eqs. 6 and 7), the critical length of Eq. (9) and the arrester-bed length of Eq. (10), plus a main block that prints the results of the manuscript. |
| `entry_speed_data.json` | Input data: grades of the 50 m segments of the five study sites and of the México–Puebla descent (150D), and the passage times of the documented runaway event. |

## Requirements and execution

- Python 3 and NumPy. Tested with Python 3.13 and NumPy 2.5.
- Run `entry_speed_models.py` with Python from this folder, because the script reads `entry_speed_data.json` from the working directory. The run takes about one second and prints the results to the console.

## Data (`entry_speed_data.json`)

- `source`: origin of the data (Guzmán Burelos, 2025, master's thesis, Universidad Autónoma de Querétaro, Tables 12–17 and 24).
- `segments`: for each site (`57D-a`, `57D-b`, `14D-a`, `14D-b`, `14D-c` and `150D`), a list of `[length (m), grade (%)]` pairs ordered from the start of the descent to the ramp entrance. Grades are negative on descents.
- `video`: cumulative distance `x_m` (m) and passage time `t_s` (s) at the 122 control points of the documented runaway event on the México–Puebla highway (150D).

## Models and conventions

- **Rakha's model, operational form (Eq. 8):** F_D [kgf] = 270·P·K/V − (K_A·A·V² + K_R·W + W·G/100), with P in hp, V in km/h, A in m², W in kg and G in % (negative on descents).
  - Base parameters (Table 3): P = 278 hp, K = 0.80, A = 11.05 m², K_A = 0.005, K_R = 0.012.
  - `rakha_inverse` integrates with the inverse incremental scheme of the manuscript (ΔV = 2 km/h) on a constant grade.
  - `rakha_space` integrates over distance (1 m steps by default) on a constant or variable grade.
- **Wind** (`wind` argument) replaces V with the relative air speed in the aerodynamic term; positive values are tail wind.
- **Energy balance:** `eq6` is the NOM-036-SCT2-2023 equation (Eq. 6); `eq7` is the frictionless balance (Eq. 7); `nom_segments` applies Eq. (6) segment by segment.
- **Variable grade:** `segment_profile` builds the elevation profile from the segments and smooths it with a 250 m moving average (no smoothing for the runaway event).

## Output and correspondence with the manuscript

| Printed block | Manuscript |
|---|---|
| Table 4 – entry speeds, constant grade | Table 4 (16, 27.5 and 39 t; Eqs. 6 and 7) |
| Table 5 – variable grade | Table 5 |
| Eq. 9 – critical lengths | Eq. (9) and Fig. 20c |
| Table 6 – sensitivity at 14D-b | Table 6: base case, K_A, tractive term, GVW and K_R rows |
| Table 7 – documented runaway event | Table 7 |
| Table 8 – effective bed length | Table 8 and Eq. (10) |
