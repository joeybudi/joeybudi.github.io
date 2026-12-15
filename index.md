---
layout: splash
title: "Joey Budi"
permalink: /
header:
  overlay_image: /images/banner.jpg
  overlay_filter: 0.4
excerpt: "Agronomy data analyst · data science for agriculture · Tangerang, Indonesia"
feature_row:
  - image_path: /images/projects/planting-date-forecast.svg
    alt: "Cartoon of a tractor planting a field beside a calendar"
    title: "Forecasting planting dates from field history"
    excerpt: "**Planting dates**<br>One XGBoost model on Spark that starts from each field's usual planting day plus the expected January-March rainfall shift by crop and soil drainage, then learns corrections. Tested forward in time against simple baselines.<br><br>*Built for: pre-filling planting dates for enrolled growers, so onboarding asks them to confirm, not type.*"
    url: /projects/planting-date-forecast/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/product-name-matching-chart.png
    alt: "Chart from the notebook: how the matching methods were built"
    title: "Matching product names from different sources to the product catalogue"
    excerpt: "**Record linkage**<br>Five methods compared, from hand rules to LightGBM and an LLM; then the method of record end to end: a learned code core per brand, exact code confirmation and a trait gate, on Spark.<br><br>*Built for: matching product ID names from different sources to the product catalogue.*"
    url: /projects/product-name-matching/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/biologicals-share.svg
    alt: "Cartoon of a crop protection jug and a biological jug on a shelf beside a pie chart"
    title: "Biologicals vs crop protection: share by retailer"
    excerpt: "**Retail analytics**<br>For crop input uses with a biological alternative: each retailer's revenue-weighted biological share, the leading products, the trend by year, and a map. PySpark.<br><br>*Built for: retailers' sales of white-label vs branded products; shown here on biologicals vs crop protection.*"
    url: /projects/biologicals-share/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/farmer-segmentation-chart.png
    alt: "Chart from the notebook: grower segments on the first two principal components"
    title: "Segmenting growers by practices, soils and climate"
    excerpt: "**Grower segmentation**<br>K-means and PCA in Spark ML: two runs, outliers set aside by rule, log size and per-acre rates, silhouette to pick the number of segments, and segment profiles.<br><br>*Built for: tailoring outreach in a sustainability program to groups of similar growers.*"
    url: /projects/farmer-segmentation/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/product-response-chart.png
    alt: "Chart from the notebook: phosphorus effect bucket by product and location"
    title: "Product yield by location: phosphorus, nitrogen and soil effects"
    excerpt: "**Exploratory data analysis**<br>Phosphorus, nitrogen and soil effects per product, from simple rules to location-paired gains to per-product mixed models in R (lme4, emmeans), checked against agronomist ratings.<br><br>*Built for: statistical analysis on evaluating yield response to management across trial locations.*"
    url: /projects/product-response/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/watershed-parcels-chart.png
    alt: "Map from the demo: yield by watershed"
    title: "Field data by watershed with Spark, Sedona and R"
    excerpt: "**Geospatial analysis on watersheds**<br>USGS watersheds in Spark with Apache Sedona, synthetic fields, R maps by watershed, and a spatial join for overlapping fields.<br><br>*Built for: our team project demo that my colleagues presented at the Databricks Data + AI Summit 2023.*<br>*Credits: Cort Lunke and Nara Khou, for the development of this project.*"
    url: /projects/watershed-parcels/
    btn_label: "View project"
    btn_class: "btn--primary"
---

<p><strong>Agronomy data analyst</strong></p>
<ul>
  <li>10 years of experience: 6 years building data analytics solutions for a Fortune 250 agriculture company and 4 years in agronomy research</li>
  <li>Data science, engineering and agronomy: deliver sales, product and scientific insights for clients in agronomy field research and sustainability marketing, in the US Midwest and Indonesia / tropical contexts</li>
</ul>

<h2 id="projects">Selected Projects</h2>
<p class="project-note">Notebooks from my work, rebuilt on mock data so the methods can be shared without the original data.</p>

{% include feature_row %}

<h2>Resume</h2>
<p>Experience, education, publications and skills are on the <a href="/cv/">resume page</a>.</p>

<h2>Other fun stuff</h2>
<p>Music, football, mountains, coffee and field work: <a href="/fun-stuff/">see the photo gallery</a>.</p>

<h2>Contact</h2>
<p><a href="mailto:joshuabudi16@gmail.com">joshuabudi16@gmail.com</a> · <a href="https://www.linkedin.com/in/jbudi">LinkedIn</a> · <a href="https://github.com/joeybudi">GitHub</a></p>
