# NYC (Manhattan) data products

Built by `python3 -m rhsim.data.nyc` from one month of TLC high-volume FHV trip records.
Spec: `docs/deep_dives/strategic_agents/model_design.md`, sections 2 and 7.

## Source

- Trip records: https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_2024-03.parquet
  (21,280,788 rows, March 2024).
- Zones: `taxi_zone_lookup.csv` (Borough, Zone) and `taxi_zones.zip` (shapefile, NY State Plane feet).

The raw parquet and shapefile are not stored in the repository.

## Filters

- **Demand (`demand.npz`)**: every trip whose pickup and dropoff zones are both Manhattan zones and whose
  `request_datetime` falls in March 2024 on a Monday to Friday. Requests are counted as recorded, without the
  quality filters below, because an unusual trip record is still a request.
- **Trip statistics, fares and waits**: Manhattan-to-Manhattan trips with `trip_time > 60` s,
  `trip_miles > 0`, `base_passenger_fare > 0`, and a valid pickup time. These trips are kept for all dates
  in the file. Waits with pickup before request are dropped (26,022 trips).

Result: 5,768,519 trips kept for statistics. 3,743,588 weekday requests in the month.

## Zones

69 Manhattan zones, sorted by `LocationID`. All were present in the shapefile. Centroids are area-weighted
over polygon parts and holes, in feet. `region` is an equal-count band of centroid northing: region 0 is
the southernmost and region 5 the northernmost (11 or 12 zones per region).

## Files

| File | Contents | Shape / keys |
|---|---|---|
| `zones.csv` | LocationID, zone, region, x_ft, y_ft | 69 rows |
| `demand.npz` | `lam` (float32): mean weekday requests per 15-minute period, origin and destination. `zone_ids`. `n_weekdays` (21). | `lam` is (96, 69, 69) |
| `od_stats.npz` | `trip_min`, `trip_miles` (median per pair), `count` (kept trips per pair), `filled` (bool), `zone_ids` | (69, 69) each |
| `wait_stats.npz` | `median_wait_min` (median pickup minus request, by origin zone and request hour; NaN where fewer than 20 observations), `count`, `zone_ids` | (69, 24) each |
| `fare_model.json` | OLS fare coefficients, R², median driver pay ratio, commission estimate, log-ratio dispersion, speed fit | JSON |

`lam` is in requests per weekday per period, so `lam.sum()` is the mean number of requests per weekday.
Periods are local clock time, 0 to 95 (00:00 to 23:45).

## Sparse pairs

Pairs with fewer than 20 kept trips use fallbacks, and `filled` marks them (771 of 4,761 pairs).

- Off-diagonal: miles = max(0.3, 1.3 × centroid distance in miles). Minutes = miles / v_fit × 60.
- Diagonal with at least one trip: observed within-zone medians are kept.
- Diagonal with no trips: 0.5 miles, converted to minutes the same way.
- `v_fit` = 9.02 mph, the median of trip_miles / trip_time over all kept trips.

## Fare model

`base_passenger_fare ~ 1 + trip_miles + trip_time_minutes`, fitted by OLS on a random sample of 2,000,000
kept trips (seed 0). Coefficients: b0 = 5.58, b_miles = 1.52, b_minutes = 0.71, R² = 0.56.

`commission_hat` = 1 − median(driver_pay / base_passenger_fare) over kept trips with positive driver pay
(5,767,068 trips). The median ratio is 0.673, so commission_hat = 0.327. The standard deviation of the
log ratio is 0.235.

## Limitations

- **Demand is censored by supply.** Unfulfilled requests are absent from the records, so `lam` is a lower
  bound on latent demand. Sweep a latent-demand multiplier θ_D ≥ 1 in experiments.
- **No supply-side data.** The records have no driver identifier, surge multiplier, declined offers or idle
  time.
- **Manhattan only.** Trips leaving or entering Manhattan are excluded, so supply moving in or out is not
  modelled.
- **One month.** Only March 2024 is used. Weekday demand is a mean over 21 weekdays with no day-to-day
  variation.
- **Wait times include the driver's travel to the pickup.** They are a validation target, not a measure of
  rider wait alone.
- **Trip statistics use all dates in the file**, including any records outside March 2024. Demand is
  restricted to March 2024.
