"""患者业务逻辑层：委托 repositories/patient_repo 执行 SQL。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories import patient_repo


# ---- 对外 API（签名不变） ----

def search_patients(keyword="", status="全部", page=1, page_size=20):
    return patient_repo.search(keyword, status, page, page_size)


def add_patient(name, treatment, days_post_op, label="", next_followup=None, next_visit=None):
    return patient_repo.insert(name, treatment, days_post_op, label, next_followup, next_visit)


def update_patient(patient_id, **kwargs):
    patient_repo.update(patient_id, **kwargs)


def delete_patient(patient_id):
    patient_repo.delete(patient_id)


def get_stats():
    return patient_repo.get_stats()


def get_patient_detail(patient_id):
    return patient_repo.get_detail(patient_id)


def get_label_distribution():
    return patient_repo.get_label_distribution()


def get_followup_trend(days=14):
    return patient_repo.get_followup_trend(days)
