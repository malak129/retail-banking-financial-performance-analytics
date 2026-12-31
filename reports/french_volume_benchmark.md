# French dataset full-window volume benchmark

Status: benchmark complete; the approved 2,000-customer French dataset was subsequently generated and validated.

## Configuration

Source: [synthetic-bank-dataset](https://github.com/mbazouz/synthetic-bank-dataset), French locale  
Command:

```powershell
& ..\..\.venv\Scripts\python.exe -m bank_gen.main `
  --country fr --customers 500 --output benchmark_fr_500_3y `
  --seed 4242 --format csv
```

The command used the generator defaults from `bank_gen/config.py`: `DEFAULT_END_DATE=date.today()` and `DEFAULT_START_DATE=DEFAULT_END_DATE - 365*3 days`. The generated report recorded `2023-12-28` through `2026-12-27`, 1,096 calendar days. This is the complete evergreen three-year window supported by the generator, not the shortened sample window.

## Measured result

| Measure | Result |
|---|---:|
| Customers | 500 |
| Accounts | 1,513 |
| Cards | 933 |
| Subscriptions | 3,386 |
| Loans | 232 |
| Merchants | 148 |
| Transactions | 1,148,306 |
| Generation elapsed time | 68.34 seconds wall-clock; 66.91 seconds in generator report |
| CSV output size | 276,678,218 bytes (263.86 MiB) |
| Currency | EUR |
| Foreign transactions | 0 |
| Seed | 4242 |

The transaction rate is 2,296.6 transactions/customer over the window. The 500-customer result is consistent with the README's approximate 1.16-million estimate; the shortened three-month sample must not be extrapolated to three years.

## Planning estimates

Assuming near-linear customer scaling from this benchmark:

| Customers | Transactions | CSV bytes | CSV size | Time |
|---:|---:|---:|---:|---:|
| 2,000 | 4,593,224 | 1,106,712,872 | 1.03 GiB | 4.6 minutes |
| 2,200 | 5,052,546 | 1,217,384,159 | 1.13 GiB | 5.0 minutes |
| 12,000 | 27,559,344 | 6,640,277,232 | 6.18 GiB | 27.3 minutes |

The 2,200 byte figure is an extrapolated planning value, not a measured final file size; it is approximately 1.22 GB (1.13 GiB). The 12,000 estimate is approximately 24 times the benchmark. Real runtime and output can vary with customer mix, filesystem throughput, and any Parquet output.

## Recommendation

Use **2,000 customers, seed 4242, the default three-year window, and CSV first** for the French dataset. It should produce roughly 4.6 million transactions and about 1.03 GiB of CSV, which is substantial but practical for local PostgreSQL loading, profiling, and Power BI. Use 2,200 only if a five-million-row target and the associated local storage/load time are acceptable.

The benchmark supports the selected 2,000-customer configuration for local PostgreSQL, profiling, and Power BI workloads.
