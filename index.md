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
  - image_path: /images/projects/hybrid-name-matching.svg
    alt: "Cartoon of a seed bag with a tag pointing to a matching list entry"
    title: "Matching hybrid ratings to the product catalogue"
    excerpt: "**Record linkage**<br>Five methods compared, from hand rules to LightGBM and an LLM; then the method of record end to end: a learned code core per brand, exact code confirmation and a trait gate, on Spark.<br><br>*Built for: linking rated corn hybrids to every catalogue item of the same hybrid.*"
    url: /projects/hybrid-name-matching/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/private-label-share.svg
    alt: "Cartoon of two product jugs, a flagship and a store-brand version, side by side"
    title: "Private label vs flagship brand share by retailer"
    excerpt: "**Retail analytics**<br>For specialty inputs sold in both versions: each retailer's revenue-weighted private label share, the most exposed products, the trend by year, and a map. PySpark.<br><br>*Built for: seeing where a flagship brand is being substituted by retailers' own labels.*"
    url: /projects/private-label-share/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/farm-system-clusters.svg
    alt: "Cartoon of colored dot clusters and a scatter chart"
    title: "Segmenting growers by practices, soils and climate"
    excerpt: "**Grower segmentation**<br>K-means and PCA in Spark ML: two runs, outliers set aside by rule, log size and per-acre rates, silhouette to pick the number of segments, and segment profiles.<br><br>*Built for: tailoring outreach in a sustainability program to groups of similar growers.*"
    url: /projects/farmer-segmentation/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/hybrid-response.svg
    alt: "Cartoon of sprayed and unsprayed corn plots beside a heatmap and a map pin"
    title: "Hybrid response by location: fungicide, nitrogen, soil and more"
    excerpt: "**Trial analytics**<br>Simple rules vs location-paired gains vs per-hybrid mixed models in R (lme4, emmeans) for fungicide, nitrogen, soil, population and yield environment, checked against agronomist ratings.<br><br>*Built for: rating how corn hybrids respond to management across trial locations.*"
    url: /projects/hybrid-response/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/watershed-parcels.svg
    alt: "Cartoon of a watershed with a river and small field plots"
    title: "Field data by watershed with Spark, Sedona and R"
    excerpt: "**Watershed analytics**<br>USGS watersheds in Spark with Apache Sedona, synthetic fields, R maps by watershed, and a spatial join for overlapping fields.<br><br>*Built for: a demo I presented with colleagues at the Databricks Data + AI Summit 2023.*"
    url: /projects/watershed-parcels/
    btn_label: "View project"
    btn_class: "btn--primary"
---

<p><strong>Agronomy data analyst</strong> · ~10 years in ag data science, engineering and research · US Midwest and Indonesia · based in Tangerang, Indonesia</p>

<h2 id="projects">Projects</h2>
<p class="project-note">Notebooks from my work, rebuilt on mock data so the methods can be shared without the original data.</p>

{% include feature_row %}

<h2>Resume</h2>

<h3>Experience</h3>
<ul>
  <li><strong>Senior Data Analyst</strong>, WinField United, Land O'Lakes · May 2025 – present · remote
    <ul>
      <li>Agronomy trial analytics: trial design, mixed models, hybrid response ratings</li>
      <li>Product data: matching hybrid ratings to the item master (PySpark, Databricks)</li>
      <li>ML: XGBoost forecasting, clustering; geospatial joins (Sedona, GeoPandas, ArcGIS)</li>
      <li>ETL pipelines (Databricks, Snowflake, SQL, Git, CI/CD); Power BI dashboards</li>
    </ul></li>
  <li><strong>Senior Data Analyst</strong>, Truterra, Land O'Lakes · Oct 2024 – Jun 2025</li>
  <li><strong>Data Analyst</strong>, Truterra, Land O'Lakes · Nov 2021 – Oct 2024 · Minneapolis, MN
    <ul>
      <li>Carbon inset and offset markets; crop sustainability insights</li>
      <li>Databricks, PySpark, Python, R, Power BI</li>
    </ul></li>
  <li><strong>Precision Ag Data, Advisor Support</strong>, Premier Crop Systems · Feb – Nov 2021 · Des Moines, IA
    <ul><li>Variable-rate seeding, fertilizer prescriptions, ROI analyses</li></ul></li>
  <li><strong>Precision Soil Sampling Technician</strong>, SoilView · Sep 2020 – Jan 2021 · Ames, IA
    <ul><li>GPS grid soil sampling, ~18 grower fields a week</li></ul></li>
  <li><strong>Graduate Research Assistant, Agronomy</strong>, Iowa State University · 2017 – 2020
    <ul>
      <li>5+ field experiments on soybean sudden death syndrome; 30+ datasets analyzed</li>
      <li>Economics of fungicidal seed treatments (USDA-NIFA); mentored 7 undergraduates</li>
    </ul></li>
  <li><strong>Agricultural Research Specialist</strong>, University of Texas at Austin · 2016 – 2017 · Columbia, MO
    <ul><li>Multi-state crop phenotyping: photosynthesis, root microbiome (NSF switchgrass)</li></ul></li>
</ul>

<h3>Consulting and volunteering</h3>
<ul>
  <li><strong>Farm Data Consultant</strong>, PT Salam Growing Centers (organic vegetables, Tasikmalaya, West Java) · 2026 – present</li>
  <li><strong>Conference Director</strong>, Fellowship of Indonesian Christians in America · 2018 – 2022</li>
</ul>

<h3>Education</h3>
<ul>
  <li><strong>M.S. Sustainable Agriculture</strong>, Iowa State University · 2020 · minors: Statistics, Plant Pathology</li>
  <li><strong>B.S. Biology</strong>, Calvin University · minors: Biochemistry, Biotechnology</li>
</ul>

<h3>Skills</h3>
<ul>
  <li>Python, PySpark, SQL, R · Databricks, Snowflake, Git</li>
  <li>XGBoost, LightGBM, mixed models (lme4, emmeans), clustering, time series</li>
  <li>Geospatial: Apache Sedona, GeoPandas, ArcGIS · Power BI</li>
</ul>

<h3>Publications and awards</h3>
<ul>
  <li>M.S. thesis: <a href="https://dr.lib.iastate.edu/entities/publication/8b5317db-a2cb-4802-88c0-162ff499cb0f">Approaches to sustainable management of sudden death syndrome of soybean</a> · 2020</li>
  <li>Van Dyke et al., <em>Ichthyology &amp; Herpetology</em> · 2023 · <a href="https://doi.org/10.1643/i2021132">doi.org/10.1643/i2021132</a></li>
  <li>Poster: <a href="https://github.com/joeybudi/fluopyramecon">economics of fluopyram seed treatment</a> · NE Plant, Pest &amp; Soils Conference · 2020</li>
  <li><a href="https://github.com/zahrakhoshmanesh/SentiAnalyzer">SentiAnalyzer</a>, R package for sentiment analysis · 2019</li>
  <li>ISU Emerging Leader · 2020 · 2nd place poster, ISU Sustainable Agriculture Symposium · 2019</li>
  <li>Speaker, Databricks Data + AI Summit · 2023 (watershed analytics with Spark and Sedona)</li>
</ul>

<h3>Certifications</h3>
<ul>
  <li>Resource Global cohort (2024) · DataCamp: pandas, Python (2021–22) · GeoPandas (Kaggle, 2021) · Power BI, PostgreSQL (LinkedIn, 2020–21) · Permaculture Design Certificate (2016)</li>
</ul>

<h2>A bit more</h2>
<ul>
  <li>From Indonesia; 10+ years studying and working in Michigan, Missouri, Iowa and Minnesota before coming home</li>
  <li>Field work in Costa Rica (tropical crop management) and Ecuador (agroforestry)</li>
  <li>"Jowi" is how people often spell my name; it's the easy way to say ˈjō-ē, and it shortens Joshua Winaya</li>
</ul>
<p>Here's a Spotify playlist of my favorite songs:</p>
<iframe src="https://open.spotify.com/embed/playlist/0fTwi76NtJE6KD9EZxpsRV" width="300" height="380" frameborder="0" allow="encrypted-media"></iframe>

<h2>Contact</h2>
<p><a href="mailto:joshuabudi16@gmail.com">joshuabudi16@gmail.com</a> · <a href="https://www.linkedin.com/in/jbudi">LinkedIn</a> · <a href="https://github.com/joeybudi">GitHub</a></p>
