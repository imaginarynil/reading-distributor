# reading-distributor

Distribute reading sessions bottom-up or top-down

## How to Use

```
usage: distributor.exe [option] input_file_path start_date

positional arguments:
  input_file_path       input file path
  start_date            first reading date. date format is month/day/year.

options:
  -h, --help            show this help message and exit
  -e, --end_date END_DATE
                        last reading date. date format is month/day/year.
  -o, --output OUTPUT   custom output file path
  -ex, --exclude EXCLUDE [EXCLUDE ...]
                        exclude certain days. day format is the first 3 letters, e.g., "sun" and "sat".
  -np, --npage NPAGE    number of pages to read daily
```

### Examples

```
distributor.exe in.xlsx 1/1/2027 -e 2/28/2027 -ex sun sat -o out1.xlsx
```
**Explanation**: Read from `in.xlsx`. Distribute readings from 1/1/2027 to 2/28/2027 (inclusive) and exclude Sundays and Saturdays. Output the result as `out1.xlsx`.

```
distributor.exe in.xlsx 1/1/2027 -ex sun sat -o out2.xlsx -np 10
```

**Explanation**: Read from `in.xlsx`. Distribute readings starting 1/1/2027, set each day to `10` pages, and exclude Sundays and Saturdays. Output the result as `out2.xlsx`.

## Tips

- Set number of weeks equals to number of chapters
- Distribute pages evenly in those dates. Use start date and end date from the previous step (the weeks).
- Follow the weekly portion and track progress weekly