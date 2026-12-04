-- Dimension IDs are source-scoped; similarly named products are not cross-year matches.
CREATE TABLE sources(source_id VARCHAR PRIMARY KEY, collection_year INTEGER, label VARCHAR, article_url VARCHAR);
CREATE TABLE brands(brand_id VARCHAR PRIMARY KEY, source_id VARCHAR REFERENCES sources(source_id), brand VARCHAR);
CREATE TABLE products(product_id VARCHAR PRIMARY KEY, brand_id VARCHAR REFERENCES brands(brand_id), product VARCHAR);
CREATE TABLE markets(market_id VARCHAR PRIMARY KEY, source_id VARCHAR REFERENCES sources(source_id), market VARCHAR, retailer VARCHAR);
CREATE TABLE shade_observations(
 observation_id VARCHAR PRIMARY KEY, source_id VARCHAR REFERENCES sources(source_id),
 source_row INTEGER, brand_id VARCHAR REFERENCES brands(brand_id), product_id VARCHAR REFERENCES products(product_id),
 market_id VARCHAR REFERENCES markets(market_id), collection_date VARCHAR, shade_name VARCHAR, shade_specific VARCHAR,
 shade_label VARCHAR, hex VARCHAR, hsl_lightness DOUBLE, lightness_bin VARCHAR, source_lightness VARCHAR,
 source_lightness_model VARCHAR, source_group INTEGER, source_brand_code VARCHAR, source_product_code VARCHAR,
 url VARCHAR, img_src VARCHAR, exact_repeat_flag BOOLEAN, candidate_repeat_flag BOOLEAN, categories VARCHAR, original_json VARCHAR
);
CREATE VIEW observations AS
 SELECT s.*, b.brand, p.product, m.market, m.retailer, d.collection_year
 FROM shade_observations s
 INNER JOIN brands b ON s.brand_id=b.brand_id
 INNER JOIN products p ON s.product_id=p.product_id AND p.brand_id=b.brand_id
 INNER JOIN markets m ON s.market_id=m.market_id
 INNER JOIN sources d ON s.source_id=d.source_id;
