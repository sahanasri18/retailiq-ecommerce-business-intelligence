# RetailIQ Dashboard Guide

## Run locally

From the repository root:

```bash
pip install -r requirements.txt
python src/generate_data.py
streamlit run app.py
```

Streamlit opens the dashboard in a browser. The default sample contains 250 synthetic customers, 60 products and 800 orders.

## Dashboard filters

- **Order date range:** Restricts orders to the selected dates.
- **Order status:** Includes selected statuses in order counts and cancellation rate.
- **Product category:** Includes orders containing at least one selected category; product revenue and units are calculated from matching order lines.
- **Customer state:** Restricts orders to customers in selected states.

## Metrics

- Selected-category revenue is the sum of delivered order-item line totals for selected categories.
- Completed orders counts Delivered orders in the filtered selection.
- Revenue per completed order divides selected-category revenue by those completed orders.
- Cancellation rate is Cancelled orders divided by all orders in the filtered selection.
- Units sold counts delivered units from selected categories.
- City revenue uses full order totals for delivered orders in the filtered selection.

The dashboard validates the source CSVs before displaying results. If data files are missing, generate them with the command above. If validation fails, correct the data rather than relying on misleading charts.

All records are synthetic. Dashboard metrics are demonstration outputs, not real company performance.
