from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Add src to path so Airflow can find modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.pipeline.train_task import TrainingPipeline
from src.registry.manager import registry

default_args = {
    'owner': 'kairos_ai',
    'depends_on_past': False,
    'email_on_failure': True,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def train_job(**kwargs):
    pipeline = TrainingPipeline()
    # Save to a temporary location
    output_path = "/tmp/new_ranker.onnx"
    pipeline.run(data_path="s3://datalake/latest", output_path=output_path)
    return output_path

def evaluate_and_register(**kwargs):
    ti = kwargs['ti']
    model_path = ti.xcom_pull(task_ids='train_model')
    
    # 1. Evaluate Logic (Simulated)
    # Compare AUC/NDCG of new model vs old model
    is_better = True # Mock evaluation result
    
    if is_better:
        # 2. Register to Staging
        staged_path = registry.register_staging(model_path, {"accuracy": 0.88})
        
        # 3. Auto-Promote (Or wait for manual approval)
        registry.promote_to_prod(staged_path)
        print("🚀 Model Promoted to Production!")
    else:
        print("⚠️ New model performance degraded. Discarding.")

with DAG(
    'kairos_retraining_v1',
    default_args=default_args,
    description='Weekly retraining of Ranking Model',
    schedule_interval=timedelta(days=7),
    start_date=datetime(2023, 1, 1),
    catchup=False,
) as dag:

    t1 = PythonOperator(
        task_id='train_model',
        python_callable=train_job,
    )

    t2 = PythonOperator(
        task_id='evaluate_and_deploy',
        python_callable=evaluate_and_register,
        provide_context=True,
    )

    t1 >> t2