"""Airflow job: run the dbt project every day at 6 am India time."""
import os

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator

DBT = os.path.expanduser("~/dbt_venv/bin/dbt")
# Set TASTY_DBT_DIR to the folder that holds dbt_project.yml
PROJECT = os.environ.get("TASTY_DBT_DIR", os.path.expanduser("~/tasty_dbt"))

with DAG(
    dag_id="tasty_dbt_daily",
    start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Kolkata"),
    schedule="0 6 * * *",
    catchup=False,
    tags=["dbt"],
) as dag:
    dbt_deps = BashOperator(task_id="dbt_deps", bash_command=f'cd "{PROJECT}" && {DBT} deps')
    dbt_snapshot = BashOperator(task_id="dbt_snapshot", bash_command=f'cd "{PROJECT}" && {DBT} snapshot')
    dbt_build = BashOperator(task_id="dbt_build", bash_command=f'cd "{PROJECT}" && {DBT} build')

    dbt_deps >> dbt_snapshot >> dbt_build
