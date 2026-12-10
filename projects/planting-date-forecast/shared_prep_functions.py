# Databricks notebook source
# [MOCK] Stand-in for the shared prep helpers, written fresh for the public rebuild.
# Same names and call signatures as the helpers the notebook uses:
#   impute_num_median_cat_mode(df, rel_error)
#   regression_evaluator(model, test_data, predictions, label_col, prediction_col)
# The header line above lets Databricks treat this file as a notebook, so %run "./shared_prep_functions"
# works there; IPython's %run finds the .py locally.

import pyspark.sql.functions as F
from pyspark.ml.evaluation import RegressionEvaluator

NUMERIC_TYPES = ("int", "bigint", "double", "float", "smallint", "tinyint")


def _dedupe_columns(df):
    """Keep the first of any repeated column name (a select can list the same column twice)."""
    seen, keep = set(), []
    for i, name in enumerate(df.columns):
        if name not in seen:
            seen.add(name)
            keep.append(i)
    if len(keep) == len(df.columns):
        return df
    dropped = len(df.columns) - len(keep)
    print(f"impute_num_median_cat_mode: dropped {dropped} repeated column(s)")
    renamed = df.toDF(*[f"{c}__{i}" for i, c in enumerate(df.columns)])
    return renamed.select([F.col(f"{df.columns[i]}__{i}").alias(df.columns[i]) for i in keep])


def impute_num_median_cat_mode(df, rel_error=0.1):
    """Fill numeric nulls with the column median and string/boolean nulls with the most common value.

    rel_error is the relative error passed to approxQuantile (0 = exact median, slower).
    """
    df = _dedupe_columns(df)
    num_cols = [c for c, t in df.dtypes if t in NUMERIC_TYPES or t.startswith("decimal")]
    cat_cols = [c for c, t in df.dtypes if t in ("string", "boolean")]
    fills = {}
    if num_cols:
        medians = df.approxQuantile(num_cols, [0.5], rel_error)
        fills.update({c: m[0] for c, m in zip(num_cols, medians) if m})
    for c in cat_cols:
        top = (df.where(F.col(c).isNotNull()).groupBy(c).count()
                 .orderBy(F.desc("count")).limit(1).collect())
        if top:
            fills[c] = top[0][0]
    # fillna ignores booleans, so fill those explicitly
    bool_cols = [c for c, t in df.dtypes if t == "boolean" and c in fills]
    out = df.fillna({c: v for c, v in fills.items() if c not in bool_cols})
    for c in bool_cols:
        out = out.withColumn(c, F.coalesce(F.col(c), F.lit(fills[c])))
    return out


def regression_evaluator(model, test_data, predictions, label_col, prediction_col):
    """Print RMSE, MAE and R2 for a fitted regression model's predictions."""
    for metric in ("rmse", "mae", "r2"):
        value = RegressionEvaluator(labelCol=label_col, predictionCol=prediction_col,
                                    metricName=metric).evaluate(predictions)
        print(f"{metric.upper():4s} = {value:.3f}")
