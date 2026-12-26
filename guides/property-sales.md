# Public property sales APIs without API keys

Read a small sample of real estate transactions from five local sources in the US. Each link sends a read-only request directly to the publisher's ArcGIS service. It selects two fields and at most two rows. No account, token, address or installation was needed in the 26 December 2026 check.

| Market | Time field | Price field | Live example |
| --- | --- | --- | --- |
| [Denver](https://www.arcgis.com/home/item.html?id=55040dd13cb647bcbc7c555a4cfd6844) | SALE_YEAR (year) | SALE_PRICE | [Get JSON](https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/arcgis/rest/services/ODC_real_property_sales_and_transfers/FeatureServer/51/query?where=SALE_PRICE+%3E+0&outFields=SALE_PRICE%2CSALE_YEAR&returnGeometry=false&resultRecordCount=2&f=json) |
| [Detroit](https://www.arcgis.com/home/item.html?id=d26fda1e80b04630a6e56627e6fbceb8) | sale_date (calendar date) | amt_sale_price | [Get JSON](https://services2.arcgis.com/qvkbeam7Wirps6zC/arcgis/rest/services/assessor_property_sales_view/FeatureServer/0/query?where=amt_sale_price+%3E+0&outFields=amt_sale_price%2Csale_date&returnGeometry=false&resultRecordCount=2&f=json) |
| [Fairfax County, VA](https://www.arcgis.com/home/item.html?id=8be946f0995241be92212f04d55d531e) | SALEDT (epoch ms) | PRICE | [Get JSON](https://services1.arcgis.com/ioennV6PpG5Xodq0/arcgis/rest/services/Tax_Administration_Real_Estate_Sales_Data/FeatureServer/0/query?where=PRICE+%3E+0&outFields=PRICE%2CSALEDT&returnGeometry=false&resultRecordCount=2&f=json) |
| [Ottawa County, MI](https://www.arcgis.com/home/item.html?id=d0d8cad4b70f40119c8f8773c8c5400b) | saledate (epoch ms) | saleprice | [Get JSON](https://services2.arcgis.com/ixRLoNIl4gmM9jgg/arcgis/rest/services/Ottawa_County_Arms_Length_Sales/FeatureServer/0/query?where=saleprice+%3E+0+AND+saledate+IS+NOT+NULL&outFields=saleprice%2Csaledate&returnGeometry=false&resultRecordCount=2&f=json) |
| [King County, WA (three-year layer)](https://www.arcgis.com/home/item.html?id=7647c29a441749a99e8da27bf1e1be36) | SaleDate (epoch ms) | SalePrice | [Get JSON](https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services/PARCEL_SALES3YR_AREA_287/FeatureServer/0/query?where=SalePrice+%3E+0&outFields=SalePrice%2CSaleDate&returnGeometry=false&resultRecordCount=2&f=json) |

## Run a sample in Python

From the repository root, run

~~~sh
python3 integrations/property_sales.py detroit
~~~

For an agent, select a key from [the five example requests](property-sales.json). Send one GET request to its URL. Fail closed if the JSON contains an error, a price is missing or the time field is empty. Read the two fields from each entry in /features/*/attributes. The example keeps the publisher's time format, so a year cannot be mistaken for a precise transaction date.

The rows are unordered examples with positive prices. They do not establish the latest sale, a valuation, title, ownership or the history of a particular home. A different city cannot substitute for a missing source. Check the local publisher's terms, coverage and refresh schedule before reuse. These services share a hosting platform.

## More public data

[Find other tools with the OLKOT API](https://olkot.com/api?utm_source=github&utm_medium=guide&utm_campaign=property_sales) · [Connect an agent](../integrations/README.md) · [Feature layer query reference](https://developers.arcgis.com/rest/services-reference/enterprise/query-feature-service-layer/)

These direct examples work independently of OLKOT search. The client license covers the code only. The source data stays with its publishers.
