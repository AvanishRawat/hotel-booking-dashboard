# Hotel Booking Dashboard

Interactive Dash app analyzing hotel booking cancellations for hotel revenue managers.
Dataset: [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Antonio et al., 2019).

**Live app:** https://hotel-booking-dashboard-4b15.onrender.com/
(hosted on Render's free plan, so the first load after a quiet period can take about a minute)

## Run locally

**You need:** Python 3.12 ([python.org](https://www.python.org/downloads/)), Git, and an
internet connection (Chart 4 loads the D3 library from a CDN).

**1. Get the code**

```bash
git clone https://github.com/AvanishRawat/hotel-booking-dashboard.git
cd hotel-booking-dashboard
```

**2. Create a virtual environment and install the packages**

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**3. Start the app** (from the project folder)

```bash
python app/app.py
```

**4. Open it:** go to http://127.0.0.1:8050 in your browser, then either click
**Use default sample data** (loads [`data/hotel_bookings.csv`](data/hotel_bookings.csv))
or **Upload CSV or Excel** with a file that has the same columns.

Stop the app with **Ctrl + C** in the terminal.

**If something goes wrong**

- *"running scripts is disabled"* when activating on Windows: run
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again.
- *Port 8050 already in use*: stop the other copy of the app, or close the
  terminal it is running in.
- *Chart 4 is blank*: check the internet connection (D3 is loaded from cdnjs).

### Project structure

```
app/app.py                     layout, upload, filters, linking, callbacks
data/clean.py                  reading and cleaning an uploaded file
data/hotel_bookings.csv        the dataset
charts/chart1.py ... chart4.py one function per chart
charts/summary.py              closing "What this means" findings
custom_component/              Chart 4: custom D3 Dash component (JavaScript + Python wrapper)
assets/style.css               page styling
tableau/                       Tableau drafts (Milestone 1)
report/figures/                chart images for the report
requirements.txt, .python-version, render.yaml   packages, Python version, Render deployment
```

## Dataset

| | |
|---|---|
| **Name** | [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle) |
| **Original source** | N. Antonio, A. de Almeida and L. Nunes, "Hotel booking demand datasets," *Data in Brief*, vol. 22, pp. 41–49, 2019 |
| **License** | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| **File** | [`data/hotel_bookings.csv`](data/hotel_bookings.csv) |
| **Size** | 119,390 rows (bookings) × 32 columns |
| **After cleaning** | 119,208 rows |

### Attribute types

| Type | Count | Columns |
|---|---|---|
| Categorical | 14 | `hotel`, `meal`, `country`, `market_segment`, `distribution_channel`, `reserved_room_type`, `assigned_room_type`, `deposit_type`, `customer_type`, `reservation_status`, `is_canceled` (0 = kept, 1 = canceled), `is_repeated_guest` (0/1), `agent` (ID code), `company` (ID code) |
| Ordinal (time) | 5 | `arrival_date_year`, `arrival_date_month`, `arrival_date_week_number`, `arrival_date_day_of_month`, `reservation_status_date` |
| Quantitative | 13 | `lead_time` (days), `stays_in_weekend_nights`, `stays_in_week_nights`, `adults`, `children`, `babies`, `previous_cancellations`, `previous_bookings_not_canceled`, `booking_changes`, `days_in_waiting_list`, `adr` (average daily rate, €), `required_car_parking_spaces`, `total_of_special_requests` |

## Cleaning

Done in [`data/clean.py`](data/clean.py).

| Step | Column(s) | What we did | Rows affected |
|---|---|---|---|
| Missing values | `children` | 4 missing values set to 0 | 0 removed |
| Missing values | `country` | 488 missing values set to "Unknown" | 0 removed |
| Missing values | `agent`, `company` | Columns dropped: mostly-empty ID numbers (16,340 and 112,593 missing) | 0 removed |
| Removed rows | `adr` | Average daily rate below €0 or €1,000 and above (data-entry errors) | 182 removed in total |
| Removed rows | `adults`, `children`, `babies` | Bookings with zero guests | (included above) |
| Type fix | `arrival_date` (new) | One real date built from year, month *name* (text) and day | — |
| Type fix | `arrival_month_num` (new) | Month as a number 1–12, so months sort in calendar order | — |
| Derived column | `total_nights` (new) | `stays_in_weekend_nights` + `stays_in_week_nights` | — |
| Derived in charts | cancellation rate | Share of bookings with `is_canceled` = 1 | — |
| Derived in charts | lead-time and ADR ranges | 30-day and €50 bins used by Chart 2 | — |

## Charts

All four charts are built for **hotel revenue managers**, who decide deposit
rules and how many rooms to overbook.

| Chart | Question it answers (for revenue managers) | Chart type | Interaction |
|---|---|---|---|
| Chart 1 | Which kinds of bookings (deposit type, market segment, customer type, distribution channel, meal plan) cancel most, so I know where to require deposits? | Bar chart | Dropdown to switch the category, tooltip, click a bar to filter the other charts |
| Chart 2 | Are bookings made further ahead, or at a higher average daily rate (ADR), canceled more, so I know which bookings need overbooking cover? | Heatmap | Tooltip, click a cell to filter Charts 1, 3 and 4 |
| Chart 3 | When in the year do cancellations peak at each hotel, so I know when to tighten or relax booking rules? | Line chart | Tooltip, click or box/lasso select months to filter Chart 2, zoom |
| Chart 4 | How long before arrival do guests cancel, so I know which cancellations leave time to resell the room and which need overbooking cover? | Custom D3 "Cancellation Countdown" (one distribution curve per market segment, counting down to arrival day) | Tooltip on hover; click a row to filter Charts 1, 2 and 3; a Chart 1 bar or Chart 2 cell filters it |

## Tableau Draft (Milestone 1)

**Submitted draft (all four charts on one dashboard):**
[View the combined dashboard on Tableau Public](https://public.tableau.com/app/profile/avanish.rawat/viz/draft_17953773327000/Dashboard) · Workbook: [`tableau/draft.twbx`](tableau/draft.twbx)

Clicking a deposit type in Chart 1 filters the other three charts, and the Hotel filter narrows the view to one hotel.

The sections below show each chart as built by its owner.


### Chart 1: Cancellation Rate by Deposit Type
Non Refund bookings cancel most: 99% vs 37% overall.

![Chart 1](report/figures/chart1.png)

[View interactive version on Tableau Public](https://public.tableau.com/app/profile/sebastian.giraldo4721/viz/HotelBookings-Chart1/Chart1)

### Chart 2: Lead Time vs. Average Daily Rate
Bookings made further ahead cancel more.

![Chart 2](report/figures/chart2.png)

[View interactive version on Tableau Public](https://public.tableau.com/app/profile/dhyani.soni/viz/Project-DS450/Chart2)

### Chart 3: Cancellation Trend
City Hotel cancels more almost every month, but Resort cancellations caught up by 2017.

![Chart 3](report/figures/chart3.png)

[View interactive version on Tableau Public](https://public.tableau.com/app/profile/avanish.rawat/viz/HotelBookingCancellationsChart3CancellationTrend_/Chart3)

### Chart 4 (mock of the custom chart): Cancellation Countdown
Group bookings cancel months ahead; Direct and Corporate cancel in the final weeks.
Each row shows when that segment's cancellations happen, counting down to arrival day (0).
The final Dash version is a custom D3 component.

![Chart 4 mock](report/figures/chart4_mock.png)

[View interactive version on Tableau Public](https://public.tableau.com/app/profile/sebastian.giraldo4721/viz/HotelBookings-Chart1/Chart4mock)
