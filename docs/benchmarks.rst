==========
Benchmarks
==========

Mimesis was faster than Faker in all **47** operations we tested. We ran
each operation **20,000** times with the ``en`` locale. The overall speedup
was about **24×**.

We measured peak memory usage with ``tracemalloc`` while generating
batches of **50,000** values. Across the four scenarios, the sum of the
peaks was about **22%** higher for Faker than for Mimesis.

We also generated **100,000** values for each of six fields (full name,
email address, username, phone number, address, and URL). On average,
**98.5%** of the values were unique for Mimesis and **79%** for Faker.

These numbers were recorded on a **MacBook Pro 14″** (Apple **M1 Pro**, **32 GB**
RAM). Timings and peak memory usage vary by machine and Python version.

Reproduce or refresh the numbers with the script in
`benchmarks <https://github.com/lk-geimfari/mimesis/tree/master/benchmarks>`_.

Timing
------

Each row sums the average times for the operations in that category.
Speedups are calculated before rounding.

+---------------------------+---------------+---------------+---------------+
| Category                  | Mimesis       | Faker         | Speedup       |
+===========================+===============+===============+===============+
| Person                    | 12 µs         | 240 µs        | 19.74×        |
+---------------------------+---------------+---------------+---------------+
| Address                   | 5 µs          | 148 µs        | 27.53×        |
+---------------------------+---------------+---------------+---------------+
| Internet                  | 11 µs         | 211 µs        | 18.70×        |
+---------------------------+---------------+---------------+---------------+
| Datetime                  | 5 µs          | 23 µs         | 5.03×         |
+---------------------------+---------------+---------------+---------------+
| Text                      | 3 µs          | 71 µs         | 26.23×        |
+---------------------------+---------------+---------------+---------------+
| Finance                   | 1 µs          | 81 µs         | 69.07×        |
+---------------------------+---------------+---------------+---------------+
| Payment                   | 9 µs          | 25 µs         | 2.67×         |
+---------------------------+---------------+---------------+---------------+
| Code                      | 6 µs          | 20 µs         | 3.67×         |
+---------------------------+---------------+---------------+---------------+
| Numeric                   | 1 µs          | 5 µs          | 4.60×         |
+---------------------------+---------------+---------------+---------------+
| Generic                   | 13 µs         | 309 µs        | 22.91×        |
+---------------------------+---------------+---------------+---------------+
| Complex operations        | 220 µs        | 5.798 ms      | 26.39×        |
+---------------------------+---------------+---------------+---------------+
| **Overall (47 ops)**      | **286 µs**    | **6.931 ms**  | **24.20×**    |
+---------------------------+---------------+---------------+---------------+

Mimesis generated full names about 27× faster than Faker, addresses about
34× faster, and company names about 150× faster. Generating 100 names in
one call was about 27× faster.

Memory
------

+------------------------------------+---------------+---------------+-----------------+
| Workload                           | Mimesis peak  | Faker peak    | Faker / Mimesis |
+====================================+===============+===============+=================+
| Names                              | 3.39 MiB      | 3.49 MiB      | 1.03×           |
+------------------------------------+---------------+---------------+-----------------+
| Emails                             | 3.81 MiB      | 3.85 MiB      | 1.01×           |
+------------------------------------+---------------+---------------+-----------------+
| Addresses                          | 3.63 MiB      | 4.92 MiB      | 1.36×           |
+------------------------------------+---------------+---------------+-----------------+
| User profiles                      | 34.54 MiB     | 43.21 MiB     | 1.25×           |
+------------------------------------+---------------+---------------+-----------------+
| **Total across scenarios**         | **45.36 MiB** | **55.48 MiB** | **1.22×**       |
+------------------------------------+---------------+---------------+-----------------+

Peaks are measured with Python’s ``tracemalloc`` for one batch run after a warm-up.

Uniqueness
----------

Sample size: **100,000**. Uniqueness is measured for one continuous generation
run (no reseeding between values).

+---------------+-------------+-------------------+-----------------+
| Operation     | Samples     | Mimesis           | Faker           |
+===============+=============+===================+=================+
| full_name     | 100,000     | 98.28%            | 70.98%          |
+---------------+-------------+-------------------+-----------------+
| email         | 100,000     | 99.81%            | 85.67%          |
+---------------+-------------+-------------------+-----------------+
| username      | 100,000     | 98.25%            | 72.05%          |
+---------------+-------------+-------------------+-----------------+
| phone_number  | 100,000     | 100.00%           | 100.00%         |
+---------------+-------------+-------------------+-----------------+
| address       | 100,000     | 99.98%            | 100.00%         |
+---------------+-------------+-------------------+-----------------+
| url           | 100,000     | 94.88%            | 46.88%          |
+---------------+-------------+-------------------+-----------------+

Across the six fields, Mimesis averaged **98.53%** unique values and
Faker averaged **79.27%**. Mimesis had a higher percentage of unique values
for four fields. Faker led on ``address``. For ``phone_number``, both
percentages rounded to **100.00%**.
