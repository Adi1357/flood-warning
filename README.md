# Flood warning system

Fetches live river levels for England, maps every gauge, and flags the rivers that are above their normal range.

![Map of river levels in England](figures/map.png)

Each dot is one of about 2,200 Environment Agency gauges. Darker blue is closer to the top of that gauge's typical range, and orange is above it.

For the highest rivers it fits a polynomial to the recent readings to see whether the level is rising or falling, then combines that with the average level to give a risk rating.

![Water level at Kielder Butteryhaugh with a polynomial fit](figures/levels.png)

## Run it

```bash
pip install .
python run.py         # prints the highest rivers, saves both figures in figures/
python check_fit.py   # tests the polynomial on recent weeks
pip install pytest && pytest
```

The API can take 30 seconds per station, so both scripts take a few minutes.

## Does the polynomial predict anything?

Not well. In the plot above the river has already started to fall, but the fit still says it is rising. `check_fit.py` tests this at 38 random stations, 1,328 forecasts in total, against simply assuming the level stays where it is. This is the mean error as a percentage of the typical range (run on 23 December 2026):

| Hours ahead | 1 | 3 | 6 | 12 |
|---|---|---|---|---|
| No change | 1.4 | 2.3 | 2.9 | 4.1 |
| Degree 4, last 2 days | 3.6 | 6.0 | 11.0 | 28.1 |
| Degree 5, last 10 days | 5.1 | 6.3 | 8.3 | 13.7 |

The fit is worst at its ends, and the end is the part a forecast needs. It is fine as a smoothed summary of the last few days, so that is all it is used for here.

## Bugs worth knowing about

- The API returns the newest reading first. The first version took the slope at the last item in the list, so it was measuring the trend from ten days ago.
- Some gauges measure height above sea level. A river at 45 m with a typical high of 50 m is not at "90% of its high", so levels are now compared within the typical range.
- Gauges that stop reporting keep their last value. Readings over a day old are ignored.

## Limits

- This is not a warning service. For real warnings use [GOV.UK](https://www.gov.uk/check-flooding).
- The risk ratings are simple thresholds that we picked. They have not been checked against real floods.
- The rating uses a ten day average, so a river that rises quickly is rated too low at first.
- The check covers about 18 days of forecasts in one winter, so it says little about large floods.

## Credits

Built with a project partner in 2023 and tidied up in 2026. The station, data fetching and sorting code started from a template by Garth N. Wells (MIT). Uses Environment Agency flood and river level data from the [real-time data API](https://environment.data.gov.uk/flood-monitoring/doc/reference) (Beta), under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
