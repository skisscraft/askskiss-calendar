# -*- coding: utf-8 -*-
"""当前任务的个人资料：环境变量 CAL_JOB 指向任务目录（含 profile.json、data.json）；未设则用迪文。"""
import os, json
BASE = os.path.dirname(os.path.abspath(__file__))
JOB = os.environ.get('CAL_JOB') or os.path.join(BASE, 'jobs', 'diwen')
P = json.load(open(os.path.join(JOB, 'profile.json'), encoding='utf-8'))
DATA = os.path.join(JOB, 'data.json')
