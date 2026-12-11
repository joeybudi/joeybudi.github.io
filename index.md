---
layout: splash
title: "Joey Budi"
permalink: /
header:
  overlay_image: /images/banner.jpg
  overlay_filter: 0.4
excerpt: "Agronomy data analyst · data science for agriculture · Tangerang, Indonesia"
feature_row:
  - image_path: /images/projects/planting-date-forecast-chart.png
    alt: "Chart from the notebook: share of forecast rows with each history column"
    title: "Forecasting planting dates from field history"
    excerpt: "**Planting dates**<br>One XGBoost model on Spark that starts from each field's usual planting day plus the expected January-March rainfall shift by crop and soil drainage, then learns corrections. Tested forward in time against simple baselines.<br><br>*Built for: pre-filling planting dates for enrolled growers, so onboarding asks them to confirm, not type.*"
    url: /projects/planting-date-forecast/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/hybrid-name-matching-chart.png
    alt: "Chart from the notebook: how the matching methods were built"
    title: "Matching hybrid ratings to the product catalogue"
    excerpt: "**Record linkage**<br>Five methods compared, from hand rules to LightGBM and an LLM; then the method of record end to end: a learned code core per brand, exact code confirmation and a trait gate, on Spark.<br><br>*Built for: linking rated corn hybrids to every catalogue item of the same hybrid.*"
    url: /projects/hybrid-name-matching/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/private-label-share-chart.png
    alt: "Chart from the notebook: private label share by retailer on a map"
    title: "Private label vs flagship brand share by retailer"
    excerpt: "**Retail analytics**<br>For specialty inputs sold in both versions: each retailer's revenue-weighted private label share, the most exposed products, the trend by year, and a map. PySpark.<br><br>*Built for: seeing where a flagship brand is being substituted by retailers' own labels.*"
    url: /projects/private-label-share/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/farmer-segmentation-chart.png
    alt: "Chart from the notebook: grower segments on the first two principal components"
    title: "Segmenting growers by practices, soils and climate"
    excerpt: "**Grower segmentation**<br>K-means and PCA in Spark ML: two runs, outliers set aside by rule, log size and per-acre rates, silhouette to pick the number of segments, and segment profiles.<br><br>*Built for: tailoring outreach in a sustainability program to groups of similar growers.*"
    url: /projects/farmer-segmentation/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/hybrid-response-chart.png
    alt: "Chart from the notebook: phosphorus response bucket by hybrid and location"
    title: "Hybrid response by location: phosphorus, nitrogen, soil and more"
    excerpt: "**Trial analytics**<br>Simple rules vs location-paired gains vs per-hybrid mixed models in R (lme4, emmeans) for phosphorus fertilizer, nitrogen, soil, population and yield environment, checked against agronomist ratings.<br><br>*Built for: rating how corn hybrids respond to management across trial locations.*"
    url: /projects/hybrid-response/
    btn_label: "View project"
    btn_class: "btn--primary"
  - image_path: /images/projects/watershed-parcels-chart.png
    alt: "Map from the demo: yield by watershed"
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

<h3>Summary</h3>
<ul>
  <li>Agronomy data analyst, 10 years: 6 building data analytics for a Fortune 250 agriculture company, 4 in agronomy research</li>
  <li>Combines data science, data engineering and agronomy into sales, product and scientific insights</li>
  <li>Agronomy research and sustainability marketing, in the US Midwest and in Indonesia / tropical agriculture</li>
</ul>

<h3>Experience</h3>
<ul>
  <li><strong>Senior Data Analyst</strong>, WinField United, Land O'Lakes · May 2025 – present · remote
    <ul>
      <li>Interactive visualizations, requirements and geospatial strategy with business partners (Power BI, ArcGIS, GeoPandas, Spark Sedona)</li>
      <li>Scoping and building a nationwide agronomy research plot program; mixed-model and regression statistics</li>
      <li>AI code agents to connect siloed datasets; entity matching with rule-based, ML and LLM methods (Databricks, PySpark)</li>
      <li>ML solutions: regional carbon-market estimation, geo-data synthesis, onboarding automation (clustering, XGBoost, time series)</li>
      <li>Building, optimizing and supervising ETL pipelines with QA validation (Databricks, Snowflake, SQL, R, Git, CI/CD, Azure DevOps)</li>
    </ul></li>
  <li><strong>Senior Data Analyst</strong>, Truterra, Land O'Lakes · Oct 2024 – Jun 2025</li>
  <li><strong>Data Analyst</strong>, Truterra, Land O'Lakes · Nov 2021 – Oct 2024 · Minneapolis, MN
    <ul>
      <li>Carbon inset and offset markets; crop production sustainability insights</li>
      <li>Data model design, preparation, cleaning, engineering and query optimization (Databricks, PySpark, Python, R, Power BI, Excel)</li>
    </ul></li>
  <li><strong>Junior Advisor Support Representative, Precision Ag Data</strong>, Premier Crop Systems · Feb – Nov 2021 · Des Moines, IA
    <ul>
      <li>Precision-ag data processing streamlined with ArcMap and the in-house database workflow</li>
      <li>Grower data work with agriculture retail partners</li>
      <li>Efficiency analyses of on-farm agronomy input trials across the Midwest</li>
    </ul></li>
  <li><strong>Precision Soil Sampling Technician</strong>, SoilView · Sep 2020 – Jan 2021 · Ames, IA
    <ul><li>High-throughput GPS grid and zone soil sampling, ~18 grower fields a week, for central Iowa retailers</li></ul></li>
  <li><strong>Agronomy Graduate Research Assistant</strong>, Iowa State University · Jul 2017 – Jun 2020 · Ames, IA
    <ul>
      <li>Soybean pathology field plots for grant-funded cover-crop and cultivar projects, planning through stand counts</li>
      <li>30+ datasets analyzed and visualized (R, Excel); 15+ field, greenhouse and lab workflows</li>
      <li>Manuscript: economic analysis of fungicide seed treatment and cropping systems for soybean sudden death syndrome</li>
      <li>Mentored 7 undergraduate assistants; seminars, meetings and poster sessions</li>
    </ul></li>
  <li><strong>Agricultural Research Specialist</strong>, University of Texas at Austin · Jun 2016 – Jun 2017 · Columbia, MO
    <ul>
      <li>Field plant populations and large-scale photosynthesis data collection (LI-6400XT)</li>
      <li>Multi-state root microbiome sampling, including writing its protocol</li>
      <li>NSF-funded switchgrass physiology and genomics (biofuel crop), UT Austin and University of Missouri</li>
    </ul></li>
  <li><strong>Earlier</strong>
    <ul>
      <li>Research Assistant, Au Sable Institute · 2015 · watershed and lab data (electrofishing, macroinvertebrates, PCR, sequencing); mottled sculpin as a watershed indicator, with the Little River Band of Ottawa Indians</li>
      <li>Permaculture Garden and Agroforestry Intern, Third Millennium Alliance, Ecuador · 2016 · Permaculture Design Certificate</li>
      <li>Sustainability Coordinator, Food Recovery Network · 2015 – 2016 · weekly food recovery to local pantries; seminars of ~100</li>
      <li>Biology Lab Teaching Assistant, Calvin University · 2013 – 2016 · chemistry, genetics and biotechnology labs</li>
    </ul></li>
</ul>

<h3>Consulting and volunteering</h3>
<ul>
  <li><strong>Farm Data Consultant</strong>, PT Salam Growing Centers (organic vegetables, Tasikmalaya, West Java) · 2026 – present</li>
  <li><strong>Conference Director</strong>, Fellowship of Indonesian Christians in America · 2018 – 2022</li>
  <li><strong>International Student Leader</strong>, International Friendship Connection · 2018 – 2023</li>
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
