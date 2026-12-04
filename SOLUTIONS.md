# Solutions and explanations

Try PRACTICE_EXERCISES.md first. Run SQL with `con.execute(query).df()` from the documented connection. Python snippets within each group assume earlier imports/data have been created; they are learning snippets, not a new pipeline. UI snippets belong in the indicated render function or app.py and need the existing imports. Fixture snippets can go into pytest files using the existing five_shades fixture and imports.

## SQL

### SQL-01: Count observations by source.

```sql
SELECT source_id, COUNT(*) AS n FROM observations GROUP BY source_id;
```

Expect 625 and 6,816. COUNT(*) includes retained repeated observations.

### SQL-02: List 2021 brands alphabetically without repeats.

```sql
SELECT DISTINCT brand FROM observations WHERE collection_year=2021 ORDER BY brand;
```

DISTINCT removes repeated brand labels in the selected source; 107 labels are expected.

### SQL-03: Count observations by brand within source.

```sql
SELECT source_id, brand_id, brand, COUNT(*) AS n FROM observations GROUP BY ALL ORDER BY n DESC;
```

Group by source and ID so similarly named brands across sources remain distinct.

### SQL-04: Find 2021 product lines with more than 20 observations.

```sql
SELECT product_id, brand, product, COUNT(*) AS n FROM observations WHERE collection_year=2021 GROUP BY ALL HAVING COUNT(*)>20 ORDER BY n DESC;
```

WHERE chooses rows before grouping; HAVING keeps qualifying groups afterward.

### SQL-05: Find observations without valid hexadecimal values.

```sql
SELECT observation_id, source_id, source_row FROM observations WHERE hex IS NULL;
```

The actual snapshots return zero rows. Null does not equal an empty string.

### SQL-06: Calculate average shades per product by brand and source using a CTE.

```sql
WITH sizes AS (SELECT source_id, brand_id, product_id, COUNT(*) AS n FROM observations GROUP BY ALL) SELECT source_id, brand_id, AVG(n) AS mean_shades FROM sizes GROUP BY ALL;
```

Count within each line first, then average those counts. Do not average lightness by mistake.

### SQL-07: Calculate each lightness bin percentage in the 2021 sample.

```sql
SELECT lightness_bin, COUNT(*) AS n, COUNT(*)*100.0/SUM(COUNT(*)) OVER () AS percent FROM observations WHERE collection_year=2021 AND hsl_lightness IS NOT NULL GROUP BY lightness_bin ORDER BY lightness_bin;
```

The denominator includes valid swatches only. Production shade_distribution.sql also restores zero-count bins.

### SQL-08: Show count and span for MAC and Morphe 2021 lines.

```sql
SELECT brand, product, COUNT(*) AS n, MAX(hsl_lightness)-MIN(hsl_lightness) AS span FROM observations WHERE collection_year=2021 AND brand IN ('MAC','Morphe') GROUP BY ALL ORDER BY brand,n DESC;
```

MAC Studio Fix Fluid: 63 and about 63.5294; Morphe Fluidity: 60 and about 72.5490. Other lines may also appear.

### SQL-09: Summarize the four 2018 sampled markets.

```sql
SELECT market, COUNT(*) AS n, COUNT(DISTINCT product_id) AS lines, AVG(hsl_lightness) AS mean_lightness FROM observations WHERE collection_year=2018 GROUP BY market ORDER BY n DESC;
```

US 444, Japan 74, India 57, Nigeria 50. Means describe selected swatches, not national populations.

### SQL-10: Join fact rows to product names using a legitimate key.

```sql
SELECT s.observation_id,p.product FROM shade_observations s INNER JOIN products p ON s.product_id=p.product_id;
```

Expected cardinality: 7,441. A product dimension has one row per product_id.

### SQL-11: Audit facts for unmatched product keys using a LEFT JOIN.

```sql
SELECT COUNT(*) AS orphans FROM shade_observations s LEFT JOIN products p ON s.product_id=p.product_id WHERE p.product_id IS NULL;
```

Expected zero. An inner join alone would hide orphans.

### SQL-12: Stack the source-specific observation IDs with UNION ALL.

```sql
SELECT source_id,observation_id FROM observations WHERE collection_year=2018 UNION ALL SELECT source_id,observation_id FROM observations WHERE collection_year=2021;
```

Expected 7,441 rows; this stacks observations instead of asserting cross-year identity.

### SQL-13: Rank product sizes within each source and brand.

```sql
WITH sizes AS (SELECT source_id,brand_id,product_id,COUNT(*) AS n FROM observations GROUP BY ALL) SELECT *,DENSE_RANK() OVER (PARTITION BY source_id,brand_id ORDER BY n DESC) AS rank FROM sizes;
```

The window keeps product rows and assigns equal rank to tied counts.

### SQL-14: Create a CASE expression for 2018 missing HSV hue and count it.

```sql
SELECT CASE WHEN json_extract_string(original_json,'$.H') IS NULL THEN 'Missing hue' ELSE 'Available hue' END AS status,COUNT(*) AS n FROM shade_observations WHERE source_id='pudding_2018' GROUP BY status;
```

Expected 12 missing and 613 available. Source HSV hue is metadata and does not drive HSL calculations.

### SQL-15: Independently calculate five-bin balance for 2021 including empty bins.

```sql
WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin), counts AS (SELECT b.bin,COUNT(o.observation_id) AS n FROM bins b LEFT JOIN observations o ON b.bin=o.lightness_bin AND o.collection_year=2021 GROUP BY b.bin), proportions AS (SELECT n*1.0/SUM(n) OVER () AS share FROM counts) SELECT 100*(1-SUM(ABS(share-.2))/1.6) AS balance FROM proportions;
```

Expected approximately 56.433392. For a fully empty population, extend with NULLIF as in the production query.

## pandas

### pandas-01: Load both original observation files without losing label text.

```python
from src.clean_data import load_raw
a=load_raw('2018_shades.csv')
b=load_raw('allShades.csv')
print(a.shape,b.shape)
```

Expect (625,10), (6816,13). Text loading protects shade labels; NA/empty cells are recognized as missing.

### pandas-02: Show missing values for every 2021 column.

```python
print(b.isna().sum())
```

name = 1,861 and specific = 1,911; the remaining 2021 columns have zero missing values.

### pandas-03: Inspect 2018 exact repeated raw rows and distinguish excess from members.

```python
print(a.duplicated().sum())
print(a.duplicated(keep=False).sum())
print(a[a.duplicated(keep=False)])
```

Four excess rows and eight group members. These are flags, not proof of shade identity.

### pandas-04: Normalize a whitespace-heavy brand name in a clearly identified toy series.

```python
import pandas as pd
s=pd.Series(['  A   Beauty ',None],dtype='string')
print(s.str.replace(r'\s+',' ',regex=True).str.strip())
```

First value is A Beauty; second stays missing. Do not convert None into the literal string None.

### pandas-05: Load cleaned observations and count product lines per source.

```python
from src.database import read_observations
f=read_observations()
print(f.groupby('source_id').product_id.nunique())
```

Expect 39 and 328 source-scoped lines.

### pandas-06: Count valid 2021 swatches in every defined lightness bin.

```python
from src.config import BINS
g=f[f.collection_year.eq(2021)]
print(g.lightness_bin.value_counts().reindex(BINS,fill_value=0))
```

Expected [11,714,1670,3432,989] in documented bin order.

### pandas-07: Calculate the mean 2021 observations per line independently.

```python
sizes=g.groupby('product_id').size()
print(sizes.mean())
```

Expected 20.7804878; compare with len(g)/g.product_id.nunique().

### pandas-08: Filter the 2018 India sample to valid HSL values at least 60.

```python
out=f[(f.collection_year==2018)&(f.market=='India')&f.hsl_lightness.ge(60)]
print(len(out))
```

Check against SQL using the same predicates; do not substitute original Lab L.

### pandas-09: Combine annotations per URL/image and verify one-to-one cardinality.

```python
from src.clean_data import clean,add_categories
c=load_raw('allCategories.csv')
joined=add_categories(clean(b,'pudding_2021'),c)
assert len(joined)==6816
assert joined.categories.notna().sum()==5305
```

The function groups category sets before a validated left join; inspect its code, then reimplement the aggregation yourself.

### pandas-10: Round-trip an actual SQL comparison export and independently verify totals.

```python
import io
from src.database import Analytics
from src.metrics import comparison_csv
e=Analytics(g)
report=pd.read_csv(io.BytesIO(comparison_csv(e.query('product_comparison'))))
assert report.shades.sum()==len(g)
e.close()
```

Expected 6,816. Also verify per-product counts and spans as the reconciliation module does.

## Streamlit

### Streamlit-01: Add a toggle to hide flagged exact-repeat members without changing the baseline default.

```python
hide=st.sidebar.checkbox('Hide flagged repeat members',value=False)
if hide:
    filtered=filtered[~filtered.exact_repeat_flag]
# Construct Analytics(filtered) only AFTER this condition.
```

State that this removes all eight members, not just four excess rows; it is a different sensitivity question.

### Streamlit-02: Add a retailer filter that updates all KPIs and charts.

```python
retailers=st.sidebar.multiselect('Retailer',sorted(base.retailer.unique()))
if retailers:
    filtered=filtered[filtered.retailer.isin(retailers)]
# Place before engine=Analytics(filtered); add its key to reset().
```

Provide a session-state key and prune stale selections just like select_many. Retailer provenance follows publisher consolidation.

### Streamlit-03: Show an additional histogram with source-specific colors.

```python
st.plotly_chart(styled(px.histogram(frame,x='hsl_lightness',color='source_id',barmode='overlay',opacity=.6)),width='stretch')
```

Use frame from the render function. Label that overlaid samples are not comparable market populations.

### Streamlit-04: Add a download of the visible shade distribution table.

```python
d=engine.query('shade_distribution')
st.download_button('Download distribution',comparison_csv(d),'shadeiq_distribution.csv','text/csv')
```

This uses the same table shown in the chart and therefore shares the current filter scope.

### Streamlit-05: Change swatch display density to include a 1,440 option and verify it.

```python
limit=st.select_slider('Swatches shown',[120,240,480,960,1440],value=240)
```

Edit the Spectrum page only. The grid display is sampled; KPIs must remain unchanged when this control changes.

## Validation

### Validation-01: Write a hand-known test for a two-shade single-bin distribution.

```python
def test_two_same_bin(five_shades):
    f=five_shades.iloc[:2].copy()
    f['hsl_lightness']=[1.,2.]
    f['lightness_bin']='0–<20'
    e=Analytics(f);r=e.query('kpis').iloc[0];e.close()
    assert r.balance==0
    assert r.category_coverage==20
```

The expected values are derived on paper from one occupied bin.

### Validation-02: Test all-missing colors while retaining observation count.

```python
f=five_shades.copy()
f['hsl_lightness']=float('nan');f['lightness_bin']=None;f['hex']=None
e=Analytics(f);r=e.query('kpis').iloc[0];e.close()
assert r.observations==5 and pd.isna(r.balance)
```

This is the meaningful zero-valid denominator case, different from an empty DataFrame.

### Validation-03: Reconcile a 2021 single-brand slice independently.

```python
from src.metrics import filter_data,pandas_kpis
from src.database import read_observations
f=read_observations()
brand=f[f.collection_year.eq(2021)].brand_id.iloc[0]
subset=filter_data(f,brands=[brand])
e=Analytics(subset);actual=e.query('kpis').iloc[0];e.close()
assert actual.observations==len(subset)
assert actual.products==subset.product_id.nunique()
```

Extend the checks to average, coverage and balance; compare manually calculated examples too.

### Validation-04: Prove a duplicate annotation key would multiply an unprotected join.

```python
c=load_raw('allCategories.csv')
b=load_raw('allShades.csv')
bad=b.merge(c[['url','imgSrc','categories']],on=['url','imgSrc'],how='left')
assert len(bad)==6818
```

The bad join has two excess matches. Aggregate annotations and validate the intended one-to-one join to get 6,816.

### Validation-05: Verify a raw-file hash without running the production hash assertion.

```python
import hashlib,json
from src.config import RAW
m=json.loads((RAW/'manifest.json').read_text())
r=next(x for x in m if x['file']=='allShades.csv')
assert hashlib.sha256((RAW/r['file']).read_bytes()).hexdigest()==r['sha256']
```

This detects changed bytes, not validity of source methodology. Cross-check the commit URL too.

## Debugging

### Debugging-01: Toy bug: why does value.lstrip("#") accept ##FFFFFF? Fix it.

```python
value=value.removeprefix('#')
# Then require re.fullmatch(r'[0-9a-fA-F]{6}',value).
```

lstrip removes any number of matching prefix characters. This was the actual first-run test failure; the production code is already fixed.

### Debugging-02: Toy bug: an average uses N/B instead of N/P. Detect and repair it.

```python
# On the five-shade fixture, add a THIRD product without changing the two brands.
# Then assert mean == 5/3, not 5/2.
avg=N/P if P else None
```

The current two-brand/two-product fixture alone would not distinguish these denominators; vary them independently.

### Debugging-03: Toy bug: an INNER JOIN to observed bins omits zero bins. Repair it.

```python
# Start with the fixed five-row bins table, then LEFT JOIN observations.
# COUNT(observation_id), not COUNT(*), yields zero for unmatched bin rows.
```

Otherwise coverage denominators and balance look deceptively favorable.

### Debugging-04: Toy bug: filling missing lightness with zero changes distribution. Repair it.

```python
# Keep NaN/NULL in hsl_lightness; filter .notna() for lightness metrics.
# Never use fillna(0) for a missing swatch.
```

Zero is an actual darkest endpoint, not an unknown value.

### Debugging-05: Toy bug: a filter changes cards but not the export. Repair and test it.

```python
# Construct one Analytics(filtered) engine and pass it to the page.
# Export its product_comparison result, not an independently unfiltered database query.
assert exported.shades.sum()==len(filtered)
```

The assertion must use the same global and comparison-selection scope. The real app already reuses that SQL output.

## Business interpretation

### Business-01: Explain why 63 versus 60 observations does not establish broader coverage.

The MAC 2021 line has 63 observations / 63.5294-point HSL span; Morphe Fluidity has 60 / 72.5490. Inspect internal bins and artifacts too; these numbers alone do not quantify inclusivity.

### Business-02: Interpret 100% pooled coverage with 50.35% in one bin.

Every bin occurs somewhere in the pooled 2021 sample, but the 60–<80 bin contains 3,432 of 6,816 observations. Pooled coverage masks concentration and product-level omissions.

### Business-03: Explain what the 2018 market means can and cannot say.

They describe selected swatches: US about 59.86, Nigeria 48.84, Japan 71.73, India 69.80 HSL. Unequal purposive samples cannot estimate national preferences, population skin tones or demand.

### Business-04: Recommend the next step for an absent product bin.

Audit current product availability and verify swatches, undertones, wear performance and customer needs. Absence under filtered historical data is an investigation lead, not a market opportunity estimate.

### Business-05: Explain why naming percentages across categories can exceed 100%.

A swatch can carry several publisher-assigned categories. Each category numerator counts distinct swatches; denominators are all annotated valid swatches within the bin, not all category memberships.

