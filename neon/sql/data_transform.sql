-- table definition for taxinfo_2025
drop table if exists taxinfo_2025;
CREATE TABLE IF NOT EXISTS taxinfo_2025(id SERIAL PRIMARY KEY,
  datayear smallint NOT NULL,
  datasrc TEXT NOT NULL,
  datadate DATE NOT NULL,
  data_detail TEXT NOT NULL,
  amount_paid NUMERIC(12, 2),
  amount_own NUMERIC(12, 2),
  data_comment TEXT
  );
-- capital one credit card data transformation
insert into taxinfo_2025
(datayear, datasrc, datadate, data_detail, amount_paid, amount_own, data_comment)
select 2025 as datayear, 'capital one credit card' as datasrc,
  NULLIF(BTRIM("Transaction Date"), '')::TIMESTAMP::DATE as datadate,
  "Description" as data_detail,
  NULLIF(BTRIM("Debit"), '')::NUMERIC(12, 2) as amount_paid,
  NULLIF(BTRIM("Credit"), '')::NUMERIC(12, 2) as amount_own,
  category2 as data_comment
  from stg_data;
-- citi credit card data transformation
insert into taxinfo_2025
(datayear, datasrc, datadate, data_detail, amount_paid, amount_own, data_comment)
select 2025 as datayear, 'citi credit card -- Costco' as datasrc,
  NULLIF(BTRIM("Date"), '')::TIMESTAMP::DATE as datadate,
  "Description" as data_detail,
  NULLIF(BTRIM("Debit"), '')::NUMERIC(12, 2) as amount_paid,
  -(NULLIF(BTRIM("Credit"), '')::NUMERIC(12, 2)) as amount_own,
  TRIM(category)||'--'||TRIM("tax related") as data_comment
  from stg_data;
-- American express credit card data transformation
insert into taxinfo_2025
(datayear, datasrc, datadate, data_detail, amount_paid, amount_own, data_comment)
select 2025 as datayear, 'American express credit card' as datasrc,
  NULLIF(BTRIM("Date"), '')::TIMESTAMP::DATE as datadate,
  "Description" as data_detail,
  case when NULLIF(BTRIM("Amount"), '')::NUMERIC(12, 2) > 0 then NULLIF(BTRIM("Amount"), '')::NUMERIC(12, 2) else NULL end as amount_paid,
  case when NULLIF(BTRIM("Amount"), '')::NUMERIC(12, 2) < 0 then -(NULLIF(BTRIM("Amount"), '')::NUMERIC(12, 2)) else NULL end as amount_own,
  TRIM("Account #")||'--'||TRIM("catogery")||'--'||TRIM("tax item") as data_comment
  from stg_data;
-- Bank of America data transformation
insert into taxinfo_2025
(datayear, datasrc, datadate, data_detail, amount_paid, amount_own, data_comment)
select 2025 as datayear, 'Bank of America' as datasrc,
  NULLIF(BTRIM("Date"), '')::DATE as datadate,
  "Description" as data_detail,
  case when NULLIF(REPLACE(BTRIM("Amount"), ',', ''), '')::NUMERIC(12, 2) < 0 then -(NULLIF(REPLACE(BTRIM("Amount"), ',', ''), '')::NUMERIC(12, 2)) else NULL end as amount_paid,
  case when NULLIF(REPLACE(BTRIM("Amount"), ',', ''), '')::NUMERIC(12, 2) > 0 then NULLIF(REPLACE(BTRIM("Amount"), ',', ''), '')::NUMERIC(12, 2) else NULL end as amount_own,
  TRIM("category")||'--'||TRIM("tax related") as data_comment
  from stg_data;
-- Amazon data transformation
insert into taxinfo_2025
(datayear, datasrc, datadate, data_detail, amount_paid, amount_own, data_comment)
select 2025 as datayear, 'Amazon.com' as datasrc,
  NULLIF(BTRIM("Order Date"), '')::DATE as datadate,
  "Product Name" as data_detail,
  NULLIF(BTRIM("Total Owed"), '')::NUMERIC(12, 2) as amount_paid,
  NULL as amount_own,
  TRIM("Shipping Address") as data_comment
  from stg_data where "Order Date" is not null;
