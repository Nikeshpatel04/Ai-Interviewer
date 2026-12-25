from datetime import date
from html import escape
import time

import streamlit as st

from ai_helpers import make_questions, score_interview
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from auth import AuthError, create_account, verify_credentials
from utils import clean_one_line, read_resume


SIGNUP_URL = "?view=signup"
LOGIN_URL = "?view=login"
DEMO_URL = "?view=demo"
ALISHA_AVATAR_URL = (
    "https://images.unsplash.com/photo-1580489944761-15a19d654956"
    "?auto=format&fit=crop&w=96&h=96&q=85"
)


# Add the blue and white landing-page theme.
def get_landing_css():
    return """
    <style>
      :root {
        --blue: #2563EB;
        --blue-dark: #1D4ED8;
        --navy: #0F172A;
        --blue-secondary: #3B82F6;
        --light-blue: #EFF6FF;
        --white: #FFFFFF;
        --text: #1E293B;
        --muted: #64748B;
        --border: #E2E8F0;
      }
      html { scroll-behavior: smooth; }
      [data-testid="stAppViewContainer"] {
        background: #FFFFFF;
        color: var(--text);
      }
      [data-testid="stHeader"] { background: rgba(255,255,255,.96); }
      [data-testid="stToolbar"] { right: 1rem; }
      .block-container {
        max-width: 1180px;
        padding: 5.5rem 2rem 3rem;
      }
      .landing-nav {
        position: fixed;
        z-index: 1000;
        left: 0;
        right: 0;
        top: 0;
        height: 72px;
        background: rgba(255,255,255,.96);
        border-bottom: 1px solid var(--border);
        backdrop-filter: blur(10px);
      }
      .landing-nav-inner {
        max-width: 1180px;
        height: 72px;
        margin: 0 auto;
        padding: 0 2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
      }
      .brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        color: var(--navy);
        font-size: 18px;
        font-weight: 750;
        text-decoration: none;
      }
      .brand-mark {
        width: 38px;
        height: 38px;
        border-radius: 10px;
        display: grid;
        place-items: center;
        background: var(--blue);
        color: white;
        box-shadow: 0 8px 18px rgba(37,99,235,.18);
      }
      .nav-links {
        display: flex;
        align-items: center;
        gap: 28px;
      }
      .nav-links a {
        color: #475569;
        font-size: 14px;
        font-weight: 650;
        text-decoration: none;
      }
      .nav-links a:hover { color: var(--blue); }
      .nav-dashboard,
      .cta-primary,
      .cta-secondary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 9px;
        border-radius: 8px;
        text-decoration: none;
        font-weight: 750;
        transition: transform .18s ease, box-shadow .18s ease, background .18s ease;
      }
      .nav-dashboard {
        min-height: 42px;
        padding: 0 16px;
        color: white;
        background: var(--blue);
        font-size: 14px;
      }
      .cta-primary {
        min-height: 50px;
        padding: 0 21px;
        color: white;
        background: var(--blue);
        box-shadow: 0 10px 22px rgba(37,99,235,.16);
      }
      .cta-secondary {
        min-height: 50px;
        padding: 0 21px;
        color: var(--text);
        background: white;
        border: 1px solid var(--border);
      }
      .nav-dashboard:hover,
      .cta-primary:hover {
        background: var(--blue-dark);
        transform: translateY(-1px);
      }
      .cta-secondary:hover {
        border-color: #C3D3EA;
        transform: translateY(-1px);
      }
      .landing-section { scroll-margin-top: 92px; }
      .hero {
        min-height: 620px;
        display: grid;
        grid-template-columns: 1fr 1.08fr;
        align-items: center;
        gap: 54px;
        animation: landing-in .55s ease-out both;
      }
      .eyebrow {
        display: inline-flex;
        align-items: center;
        min-height: 30px;
        padding: 0 11px;
        border: 1px solid #BFDBFE;
        border-radius: 999px;
        color: var(--blue-dark);
        background: #F5F9FF;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: .08em;
      }
      .hero h1,
      .section-heading h2,
      .cta-heading h2 {
        color: var(--navy);
        letter-spacing: -.035em;
        margin: 18px 0 16px;
      }
      .hero h1 { max-width: 620px; font-size: clamp(42px, 5vw, 68px); line-height: 1.02; }
      .hero-description {
        max-width: 610px;
        color: var(--muted);
        font-size: 18px;
        line-height: 1.75;
      }
      .hero-actions { display: flex; gap: 12px; margin-top: 28px; }
      .trust-line {
        margin-top: 18px;
        color: #7C8AA0;
        font-size: 13px;
      }
      .hero-preview-wrap {
        position: relative;
        padding: 22px;
        border-radius: 24px;
        background: #F1F6FF;
      }
      .interview-preview {
        background: white;
        border: 1px solid var(--border);
        border-radius: 18px;
        box-shadow: 0 22px 48px rgba(15,23,42,.12);
        overflow: hidden;
      }
      .preview-toolbar {
        height: 48px;
        padding: 0 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 1px solid var(--border);
        color: var(--muted);
        font-size: 12px;
      }
      .preview-dots { display: flex; gap: 5px; }
      .preview-dots i { width: 7px; height: 7px; border-radius: 50%; background: #CBD5E1; }
      .preview-body { display: grid; grid-template-columns: 1fr 1.2fr; min-height: 380px; }
      .preview-sidebar {
        padding: 18px;
        border-right: 1px solid var(--border);
        background: #F8FAFC;
      }
      .candidate-row { display: flex; align-items: center; gap: 10px; }
      .candidate-avatar {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: #DBEAFE;
        color: var(--blue);
        display: grid;
        place-items: center;
        font-weight: 800;
      }
      .progress-label { margin: 20px 0 7px; color: var(--muted); font-size: 11px; }
      .progress-track { height: 6px; border-radius: 999px; background: #E2E8F0; overflow: hidden; }
      .progress-track span { display:block; width:66%; height:100%; background: var(--blue); }
      .preview-main { padding: 18px; }
      .avatar-stage {
        height: 165px;
        border-radius: 12px;
        background: #EAF2FF;
        display: grid;
        place-items: center;
      }
      .avatar-person {
        width: 90px;
        height: 112px;
        border-radius: 45px 45px 18px 18px;
        background: linear-gradient(145deg,#CBDCFE,#93C5FD);
        border: 7px solid white;
        box-shadow: 0 10px 22px rgba(37,99,235,.16);
        position: relative;
      }
      .question-box {
        margin-top: 12px;
        padding: 12px;
        border: 1px solid var(--border);
        border-radius: 10px;
        color: var(--text);
        font-size: 12px;
        line-height: 1.5;
      }
      .preview-score {
        margin-top: 12px;
        display: grid;
        grid-template-columns: repeat(3,1fr);
        gap: 8px;
      }
      .preview-score div {
        padding: 8px;
        border-radius: 8px;
        background: #F8FAFC;
        color: var(--muted);
        font-size: 10px;
      }
      .preview-score strong { display:block; color: var(--blue); font-size: 17px; margin-bottom: 3px; }
      .value-strip {
        display: grid;
        grid-template-columns: repeat(4,1fr);
        border: 1px solid var(--border);
        border-radius: 14px;
        background: white;
        box-shadow: 0 8px 24px rgba(15,23,42,.04);
      }
      .value-item {
        min-height: 86px;
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 18px;
        border-right: 1px solid var(--border);
        color: var(--text);
        font-size: 14px;
        font-weight: 700;
      }
      .value-item:last-child { border-right: none; }
      .line-icon {
        width: 38px;
        height: 38px;
        flex: 0 0 38px;
        border-radius: 9px;
        display: grid;
        place-items: center;
        color: var(--blue);
        background: var(--light-blue);
        border: 1px solid #DBEAFE;
      }
      .landing-section { padding: 86px 0; }
      .hero.landing-section { padding: 0 0 20px; }
      .value-strip.landing-section { padding: 0; }
      .section-heading { max-width: 680px; margin: 0 auto 42px; text-align: center; }
      .section-heading h2 { font-size: clamp(32px,4vw,46px); line-height: 1.12; }
      .section-heading p { color: var(--muted); font-size: 17px; line-height: 1.7; }
      .problem-grid { display:grid; grid-template-columns:1fr 1fr; gap:22px; }
      .challenge-panel,
      .solution-panel {
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 28px;
      }
      .solution-panel { background: #F4F8FF; border-color:#CFE0FF; }
      .panel-title { color:var(--navy); font-size:20px; font-weight:800; margin-bottom:18px; }
      .challenge-row,
      .solution-row {
        display:flex;
        gap:14px;
        padding:16px 0;
        border-top:1px solid var(--border);
      }
      .challenge-row:first-of-type,
      .solution-row:first-of-type { border-top:none; }
      .number-chip {
        width:32px;
        height:32px;
        flex:0 0 32px;
        border-radius:8px;
        display:grid;
        place-items:center;
        background:#EFF6FF;
        color:var(--blue);
        font-weight:800;
        font-size:13px;
      }
      .challenge-row strong,
      .solution-row strong { display:block; color:var(--text); margin-bottom:5px; }
      .challenge-row p,
      .solution-row p { margin:0; color:var(--muted); line-height:1.55; font-size:14px; }
      .timeline {
        display:grid;
        grid-template-columns:repeat(5,1fr);
        position:relative;
        gap:12px;
      }
      .timeline:before {
        content:"";
        position:absolute;
        left:10%;
        right:10%;
        top:28px;
        height:2px;
        background:#D8E6FF;
      }
      .timeline-step { position:relative; text-align:center; z-index:1; }
      .step-icon {
        width:58px;
        height:58px;
        margin:0 auto 14px;
        border-radius:14px;
        display:grid;
        place-items:center;
        color:var(--blue);
        background:white;
        border:1px solid #CFE0FF;
        box-shadow:0 8px 18px rgba(37,99,235,.08);
      }
      .timeline-step strong { color:var(--text); display:block; font-size:14px; }
      .timeline-step p { color:var(--muted); line-height:1.55; font-size:13px; }
      .feature-grid {
        display:grid;
        grid-template-columns:repeat(3,1fr);
        gap:16px;
      }
      .feature-card {
        min-height:210px;
        padding:24px;
        border:1px solid var(--border);
        border-radius:14px;
        background:white;
        transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease;
      }
      .feature-card:hover {
        transform:translateY(-3px);
        border-color:#BDD2F4;
        box-shadow:0 14px 28px rgba(15,23,42,.07);
      }
      .feature-card h3 { color:var(--text); font-size:17px; margin:16px 0 8px; }
      .feature-card p { color:var(--muted); font-size:14px; line-height:1.65; margin:0; }
      .score-grid { display:grid; grid-template-columns:.78fr 1.22fr; align-items:center; gap:44px; }
      .score-copy h2 {
        color:var(--navy);
        font-size:38px;
        line-height:1.15;
        letter-spacing:-.03em;
        margin:0 0 14px;
      }
      .score-copy p { color:var(--muted); line-height:1.7; }
      .score-list { margin:20px 0 0; padding:0; list-style:none; }
      .score-list li { display:flex; gap:10px; margin:12px 0; color:var(--text); font-size:14px; }
      .check { color:var(--blue); font-weight:900; }
      .score-dashboard {
        border:1px solid var(--border);
        border-radius:18px;
        background:white;
        padding:22px;
        box-shadow:0 20px 44px rgba(15,23,42,.10);
      }
      .score-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; }
      .score-header strong { color:var(--text); }
      .sample-tag { color:var(--muted); font-size:11px; background:#F1F5F9; border-radius:999px; padding:6px 9px; }
      .score-overview { display:grid; grid-template-columns:150px 1fr; gap:16px; }
      .score-circle {
        width:150px;
        height:150px;
        border-radius:50%;
        display:grid;
        place-items:center;
        border:12px solid #DBEAFE;
        border-top-color:var(--blue);
        color:var(--navy);
        text-align:center;
      }
      .score-circle strong { display:block; font-size:34px; }
      .score-circle span { color:var(--muted); font-size:11px; }
      .score-rows { display:flex; flex-direction:column; gap:8px; }
      .score-row {
        display:grid;
        grid-template-columns:1fr 54px;
        gap:10px;
        align-items:center;
        padding:10px;
        border:1px solid var(--border);
        border-radius:9px;
        font-size:12px;
        color:var(--text);
      }
      .score-row small { display:block; color:var(--muted); margin-top:3px; }
      .score-row b { color:var(--blue); text-align:right; }
      .score-bottom { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:12px; }
      .mini-panel { border:1px solid var(--border); border-radius:10px; padding:12px; font-size:12px; color:var(--text); }
      .mini-panel strong { display:block; margin-bottom:7px; }
      .mini-panel span { color:var(--muted); }
      .benefit-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }
      .benefit {
        padding:20px;
        border-left:3px solid #BFDBFE;
      }
      .benefit strong { color:var(--text); display:block; margin-bottom:7px; }
      .benefit p { color:var(--muted); font-size:13px; line-height:1.6; margin:0; }
      .closing-cta {
        margin:24px 0;
        border-radius:20px;
        padding:64px 32px;
        text-align:center;
        color:white;
        background:var(--navy);
      }
      .cta-heading h2 { color:white; max-width:750px; margin:0 auto 12px; font-size:44px; line-height:1.12; }
      .cta-heading p { color:#CBD5E1; max-width:700px; margin:0 auto 24px; line-height:1.7; }
      .cta-support { margin-top:14px; color:#94A3B8; font-size:13px; }
      .faq-list { max-width:820px; margin:0 auto; }
      .faq-list details {
        border-bottom:1px solid var(--border);
        padding:18px 4px;
      }
      .faq-list summary {
        cursor:pointer;
        list-style:none;
        color:var(--text);
        font-weight:750;
        display:flex;
        align-items:center;
        justify-content:space-between;
      }
      .faq-list summary::-webkit-details-marker { display:none; }
      .faq-list summary:after {
        content:"+";
        width:28px;
        height:28px;
        flex:0 0 28px;
        display:grid;
        place-items:center;
        border-radius:8px;
        color:var(--blue);
        background:var(--light-blue);
      }
      .faq-list details[open] summary:after { content:"−"; }
      .faq-list details p { color:var(--muted); line-height:1.7; margin:14px 44px 4px 0; }
      .landing-footer {
        border-top:1px solid var(--border);
        padding:38px 0 18px;
      }
      .footer-grid {
        display:grid;
        grid-template-columns:1.5fr 1fr 1fr;
        gap:30px;
      }
      .footer-description { color:var(--muted); max-width:420px; line-height:1.7; font-size:14px; }
      .footer-links { display:flex; flex-direction:column; gap:9px; }
      .footer-links strong { color:var(--text); margin-bottom:4px; }
      .footer-links a { color:var(--muted); text-decoration:none; font-size:14px; }
      .footer-links a:hover { color:var(--blue); }
      .copyright {
        margin-top:28px;
        padding-top:16px;
        border-top:1px solid var(--border);
        color:#94A3B8;
        font-size:12px;
      }
      @keyframes landing-in {
        from { opacity:0; transform:translateY(12px); }
        to { opacity:1; transform:translateY(0); }
      }
      @media (max-width:900px) {
        .nav-links { display:none; }
        .hero { grid-template-columns:1fr; min-height:auto; padding:40px 0 20px; }
        .hero-preview-wrap { max-width:680px; width:100%; margin:auto; }
        .value-strip { grid-template-columns:1fr 1fr; }
        .value-item:nth-child(2) { border-right:none; }
        .value-item:nth-child(-n+2) { border-bottom:1px solid var(--border); }
        .timeline { grid-template-columns:1fr; }
        .timeline:before { left:29px; right:auto; top:20px; bottom:20px; height:auto; width:2px; }
        .timeline-step { display:grid; grid-template-columns:58px 1fr; gap:14px; text-align:left; align-items:start; }
        .timeline-step .step-icon { margin:0; }
        .timeline-step div:last-child { padding-top:7px; }
        .feature-grid { grid-template-columns:1fr 1fr; }
        .score-grid { grid-template-columns:1fr; }
      }
      @media (max-width:640px) {
        .landing-nav-inner { padding:0 16px; }
        .brand { font-size:16px; }
        .nav-dashboard { padding:0 11px; font-size:12px; }
        .block-container { padding:5.2rem 16px 2rem; }
        .hero h1 { font-size:39px; }
        .hero-description { font-size:16px; }
        .hero-actions { flex-direction:column; }
        .cta-primary,.cta-secondary { width:100%; }
        .hero-preview-wrap { padding:10px; }
        .preview-body { grid-template-columns:1fr; }
        .preview-sidebar { display:none; }
        .value-strip { grid-template-columns:1fr; }
        .value-item { border-right:none; border-bottom:1px solid var(--border); }
        .value-item:last-child { border-bottom:none; }
        .landing-section { padding:58px 0; }
        .problem-grid,.feature-grid,.benefit-grid,.footer-grid { grid-template-columns:1fr; }
        .score-overview { grid-template-columns:1fr; }
        .score-circle { margin:auto; }
        .score-bottom { grid-template-columns:1fr; }
        .closing-cta { padding:48px 18px; }
        .cta-heading h2 { font-size:34px; }
      }
      @media (prefers-reduced-motion: reduce) {
        html { scroll-behavior:auto; }
        .hero { animation:none; }
        .nav-dashboard,.cta-primary,.cta-secondary,.feature-card { transition:none; }
      }
    </style>
    """


# Style account screens in the same blue-and-white visual language as the landing page.
def get_auth_css():
    return """
    <style>
      .block-container { max-width: 1040px; padding-top: 3rem; }
      .auth-brand {
        display:flex; align-items:center; justify-content:center; gap:10px;
        margin:0 auto 28px; color:#0F172A; font-size:18px; font-weight:800;
        text-decoration:none;
      }
      .auth-brand-mark {
        width:38px; height:38px; display:grid; place-items:center;
        border-radius:10px; background:#2563EB; color:white;
      }
      .auth-promo {
        min-height:490px; box-sizing:border-box; padding:42px 34px;
        border-radius:20px; color:#FFFFFF;
        background:linear-gradient(145deg,#1D4ED8,#2563EB 58%,#60A5FA);
        box-shadow:0 20px 44px rgba(37,99,235,.18);
      }
      .auth-promo .auth-kicker {
        color:#DBEAFE; font-size:12px; font-weight:800; letter-spacing:.1em;
      }
      .auth-promo h2 { color:white; font-size:34px; line-height:1.15; margin:24px 0 14px; }
      .auth-promo p { color:#EAF2FF; line-height:1.7; font-size:15px; }
      .auth-benefit {
        display:flex; align-items:flex-start; gap:12px; margin-top:22px;
        color:#F8FBFF; font-size:14px; line-height:1.5;
      }
      .auth-benefit span {
        width:24px; height:24px; flex:0 0 24px; display:grid; place-items:center;
        border-radius:50%; color:#1D4ED8; background:white; font-weight:900;
      }
      .auth-form-title { color:#0F172A; font-size:28px; letter-spacing:-.03em; margin:4px 0 6px; }
      .auth-form-subtitle { color:#64748B; margin:0 0 20px; font-size:14px; }
      .auth-switch { margin-top:14px; text-align:center; color:#64748B; font-size:14px; }
      .auth-switch a { color:#2563EB; font-weight:750; text-decoration:none; }
      .auth-note { margin-top:16px; color:#94A3B8; font-size:12px; text-align:center; }
      @media (max-width:700px) {
        .block-container { padding:2rem 1rem; }
        .auth-promo { min-height:auto; padding:26px 22px; }
      }
    </style>
    """


# Give the interview workspace the landing page's light, responsive design system.
def get_dashboard_css():
    return """
    <style>
      :root {
        --blue:#2563EB; --blue-dark:#1D4ED8; --navy:#0F172A;
        --light-blue:#EFF6FF; --text:#1E293B; --muted:#64748B;
        --border:#E2E8F0; --surface:#FFFFFF; --surface-soft:#F8FAFC;
      }
      [data-testid="stAppViewContainer"] { background:var(--surface-soft); color:var(--text); }
      [data-testid="stHeader"] { background:rgba(248,250,252,.96); }
      [data-testid="stSidebar"] { display:none; }
      .block-container { max-width:1040px; padding:1.5rem 2rem 4rem; }
      h1,h2,h3 { color:var(--navy); letter-spacing:-.025em; }
      p, label, [data-testid="stMarkdownContainer"] { color:var(--text); }
      .dashboard-brand {
        display:flex; align-items:center; gap:11px; min-height:48px;
        color:var(--navy); font-weight:800; font-size:18px;
      }
      .dashboard-brand-mark {
        width:38px; height:38px; flex:0 0 38px; display:grid; place-items:center;
        border-radius:11px; color:white; background:var(--blue);
        box-shadow:0 8px 18px rgba(37,99,235,.18);
      }
      [data-testid="stHorizontalBlock"]:has(.dashboard-brand) {
        display:flex; flex-wrap:nowrap; align-items:center; gap:12px;
        box-sizing:border-box; min-height:76px; padding:12px 16px;
        border:1px solid var(--border); border-radius:16px; background:white;
        box-shadow:0 8px 22px rgba(15,23,42,.05);
      }
      [data-testid="stHorizontalBlock"]:has(.dashboard-brand) > [data-testid="column"] {
        min-width:0;
      }
      .dashboard-profile {
        display:flex; align-items:center; justify-content:flex-start; gap:11px;
        min-height:48px;
      }
      .profile-initial {
        width:38px; height:38px; flex:0 0 38px; display:grid; place-items:center;
        border-radius:50%; background:#DBEAFE; color:var(--blue-dark);
        font-weight:800; border:2px solid white;
      }
      .profile-copy { min-width:0; }
      .profile-copy strong,.profile-copy span { display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
      .profile-copy strong { color:var(--navy); font-size:13px; }
      .profile-copy span { color:var(--muted); font-size:11px; margin-top:2px; }
      .dashboard-divider { height:1px; background:var(--border); margin:10px 0 26px; }
      .dashboard-eyebrow {
        margin:0 0 8px; color:var(--blue-dark); font-size:12px;
        font-weight:800; letter-spacing:.09em; text-transform:uppercase;
      }
      .dashboard-intro { color:var(--muted); font-size:15px; line-height:1.7; margin:0 0 22px; }
      [data-testid="stChatMessage"] {
        margin:12px 0; padding:15px 18px; border:1px solid var(--border);
        border-radius:16px; background:var(--surface); box-shadow:0 5px 16px rgba(15,23,42,.035);
      }
      [data-testid="stChatMessageAvatar"] img {
        width:42px; height:42px; object-fit:cover; border:2px solid white;
        box-shadow:0 2px 7px rgba(15,23,42,.12);
      }
      .chat-author { margin:0 0 5px; color:var(--blue-dark); font-size:12px; font-weight:800; }
      .alisha-typing {
        display:flex; align-items:center; gap:12px; width:fit-content;
        margin:14px 0; padding:12px 16px; border:1px solid var(--border);
        border-radius:16px; background:white; color:var(--muted);
        box-shadow:0 5px 16px rgba(15,23,42,.035); font-size:14px;
      }
      .alisha-typing img {
        width:38px; height:38px; object-fit:cover; border-radius:50%;
        border:2px solid white; box-shadow:0 2px 7px rgba(15,23,42,.12);
      }
      .typing-dots { display:inline-flex; gap:3px; margin-left:2px; }
      .typing-dots i {
        width:5px; height:5px; border-radius:50%; background:var(--blue);
        animation:alisha-dot 1s infinite ease-in-out;
      }
      .typing-dots i:nth-child(2) { animation-delay:.15s; }
      .typing-dots i:nth-child(3) { animation-delay:.3s; }
      @keyframes alisha-dot {
        0%,60%,100% { opacity:.35; transform:translateY(0); }
        30% { opacity:1; transform:translateY(-4px); }
      }
      [data-testid="stChatInput"] {
        border:1px solid #CBD5E1; border-radius:15px; background:white;
        box-shadow:0 8px 22px rgba(15,23,42,.07); padding:5px;
      }
      [data-testid="stChatInput"] textarea { color:var(--text); }
      [data-testid="stChatInput"] button {
        color:white; background:var(--blue); border-radius:10px;
      }
      [data-testid="stTextArea"] textarea,[data-testid="stTextInput"] input {
        border-color:#CBD5E1; border-radius:10px; background:white; color:var(--text);
      }
      [data-testid="stFileUploader"] section {
        border:1px dashed #93C5FD; border-radius:14px; background:#F8FBFF;
      }
      .stButton > button {
        min-height:42px; border-radius:9px; border-color:#CBD5E1;
        color:var(--text); font-weight:700; transition:all .16s ease;
      }
      .stButton > button[kind="primary"] {
        color:white; border-color:var(--blue); background:var(--blue);
        box-shadow:0 7px 16px rgba(37,99,235,.16);
      }
      .stButton > button:hover { border-color:var(--blue); color:var(--blue-dark); }
      .stButton > button[kind="primary"]:hover { color:white; background:var(--blue-dark); }
      [data-testid="stMetric"] {
        padding:18px; border:1px solid var(--border); border-radius:14px;
        background:white; box-shadow:0 6px 18px rgba(15,23,42,.04);
      }
      [data-testid="stExpander"] {
        border:1px solid var(--border); border-radius:12px; background:white;
      }
      [data-testid="stAlert"] { border-radius:12px; }
      @media (max-width:760px) {
        .block-container { padding:1rem 1rem 3rem; }
        .dashboard-profile { justify-content:flex-start; }
        .dashboard-divider { margin:7px 0 20px; }
        [data-testid="stChatMessage"] { padding:12px; }
        [data-testid="stHorizontalBlock"] { flex-direction:column; gap:.75rem; }
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
          width:100% !important; flex:1 1 100% !important;
        }
        [data-testid="stHorizontalBlock"]:has(.dashboard-brand) {
          align-items:stretch; gap:8px; padding:12px;
        }
      }
      @media (prefers-reduced-motion:reduce) {
        .typing-dots i,.stButton > button { animation:none; transition:none; }
      }
    </style>
    """


# Draw a small professional line icon from reusable SVG parts.
def line_icon(kind):
    icons = {
        "document": '<path d="M7 3h7l3 3v15H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
        "video": '<rect x="3" y="6" width="12" height="12" rx="2"/><path d="m15 10 6-3v10l-6-3z"/>',
        "message": '<path d="M4 5h16v12H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
        "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
        "upload": '<path d="M12 16V4M8 8l4-4 4 4"/><path d="M4 15v5h16v-5"/>',
        "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 4-7 8-7s7 2 8 7"/>',
        "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2M9 12l2 2 4-5"/>',
        "spark": '<path d="m12 3 2.2 5.8L20 11l-5.8 2.2L12 19l-2.2-5.8L4 11l5.8-2.2z"/>',
    }
    shape = icons.get(kind, icons["spark"])
    return (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{shape}</svg>'
    )


# Render the full marketing landing page above the existing interview app.
def show_landing_page():
    st.markdown(get_landing_css(), unsafe_allow_html=True)
    nav_html = f"""
    <nav class="landing-nav" aria-label="Main navigation">
      <div class="landing-nav-inner">
        <a class="brand" href="#home" aria-label="AI Interviewer home">
          <span class="brand-mark">{line_icon("spark")}</span>
          <span>AI Interviewer</span>
        </a>
        <div class="nav-links">
          <a href="#home">Home</a>
          <a href="#how-it-works">How It Works</a>
          <a href="#features">Features</a>
          <a href="#benefits">Benefits</a>
          <a href="#faq">FAQ</a>
          <a href="{LOGIN_URL}">Log in</a>
        </div>
        <a class="nav-dashboard" href="{DEMO_URL}">Try Demo <span aria-hidden="true">→</span></a>
      </div>
    </nav>
    """
    st.markdown(nav_html, unsafe_allow_html=True)

    hero_html = f"""
    <section id="home" class="landing-section hero" aria-labelledby="hero-title">
      <div>
        <span class="eyebrow">AI-POWERED INTERVIEW PREPARATION</span>
        <h1 id="hero-title">Your Next Interview. Your Best Performance.</h1>
        <p class="hero-description">Practice real-world interviews with an AI interviewer, get personalized feedback, identify missing skills, and discover what to build next—all in one place.</p>
        <div class="hero-actions">
          <a class="cta-primary" href="{SIGNUP_URL}">Create Your Account <span aria-hidden="true">→</span></a>
          <a class="cta-secondary" href="{DEMO_URL}">Try Demo</a>
          <a class="cta-secondary" href="#how-it-works"><span aria-hidden="true">▶</span> See How It Works</a>
        </div>
        <p class="trust-line">Practice smarter. Improve faster. Interview with confidence.<br>
          Already have an account? <a href="{LOGIN_URL}" style="color:#2563EB;font-weight:750;">Log in</a>
        </p>
      </div>
      <div class="hero-preview-wrap" aria-label="Illustrative AI Interviewer dashboard preview">
        <div class="interview-preview">
          <div class="preview-toolbar">
            <div class="preview-dots"><i></i><i></i><i></i></div>
            <span>Interview session</span>
            <span>02:18</span>
          </div>
          <div class="preview-body">
            <aside class="preview-sidebar">
              <div class="candidate-row">
                <div class="candidate-avatar">A</div>
                <div><strong style="font-size:12px;color:#1E293B;">Candidate</strong><br><span style="font-size:10px;color:#64748B;">AI Engineer</span></div>
              </div>
              <div class="progress-label">Interview progress</div>
              <div class="progress-track"><span></span></div>
              <div class="progress-label">Answer evaluation</div>
              <div class="preview-score">
                <div><strong>8</strong>Clarity</div>
                <div><strong>7</strong>Depth</div>
                <div><strong>8</strong>Fit</div>
              </div>
            </aside>
            <main class="preview-main">
              <div class="avatar-stage"><div class="avatar-person"></div></div>
              <div class="question-box"><strong>Question 2 of 3</strong><br>Describe a technical project and explain the decisions you made.</div>
              <div class="preview-score">
                <div><strong>82</strong>Score preview</div>
                <div><strong>3</strong>Questions</div>
                <div><strong>1</strong>Next project</div>
              </div>
            </main>
          </div>
        </div>
      </div>
    </section>
    """
    st.markdown(hero_html, unsafe_allow_html=True)

    value_items = [
        ("document", "Resume-Based Questions"),
        ("video", "AI Video & Text Interviews"),
        ("message", "Personalized Feedback"),
        ("chart", "Actionable Skill Insights"),
    ]
    value_html = '<section class="value-strip landing-section" aria-label="Platform highlights">'
    for kind, label in value_items:
        value_html += f'<div class="value-item"><span class="line-icon">{line_icon(kind)}</span><span>{label}</span></div>'
    value_html += "</section>"
    st.markdown(value_html, unsafe_allow_html=True)

    st.markdown("""
    <section id="problem" class="landing-section">
      <div class="section-heading">
        <h2>Preparing for Interviews Shouldn't Be Guesswork.</h2>
        <p>Knowing your resume is not the same as knowing how to communicate your skills in an interview.</p>
      </div>
      <div class="problem-grid">
        <div class="challenge-panel">
          <div class="panel-title">The Challenges</div>
          <div class="challenge-row"><span class="number-chip">1</span><div><strong>Uncertainty</strong><p>Not knowing what interviewers might ask.</p></div></div>
          <div class="challenge-row"><span class="number-chip">2</span><div><strong>Lack of feedback</strong><p>Practicing without understanding what needs improvement.</p></div></div>
          <div class="challenge-row"><span class="number-chip">3</span><div><strong>Skill gaps</strong><p>Not knowing which skills or projects would strengthen a resume.</p></div></div>
        </div>
        <div class="solution-panel">
          <div class="panel-title">The AI Interviewer Solution</div>
          <div class="solution-row"><span class="number-chip">1</span><div><strong>Personalized questions</strong><p>Relevant questions based on the selected job role and resume.</p></div></div>
          <div class="solution-row"><span class="number-chip">2</span><div><strong>AI-powered evaluation</strong><p>Feedback on every answer so you know what to improve.</p></div></div>
          <div class="solution-row"><span class="number-chip">3</span><div><strong>Clear next steps</strong><p>Missing-skill identification and a recommended project to build next.</p></div></div>
        </div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    timeline_steps = [
        ("user", "Enter Your Details", "Enter your name and the job role you're preparing for."),
        ("upload", "Upload Your Resume", "Upload your resume so the AI can understand your experience, projects, and skills."),
        ("video", "Choose Your Interview Mode", "Choose a video interview with an AI interviewer or a text-based interview."),
        ("message", "Complete Your Interview", "Answer personalized questions in a five-minute interview experience."),
        ("chart", "Get Your Scorecard", "Review your score, answer feedback, missing skills, and recommended project."),
    ]
    timeline_html = """
    <section id="how-it-works" class="landing-section">
      <div class="section-heading">
        <h2>From Resume to Interview-Ready in 5 Simple Steps</h2>
        <p>A guided interview experience designed to help you understand your strengths and improve your weaknesses.</p>
      </div>
      <div class="timeline">
    """
    for kind, title, description in timeline_steps:
        timeline_html += (
            '<div class="timeline-step">'
            f'<div class="step-icon">{line_icon(kind)}</div>'
            f'<div><strong>{title}</strong><p>{description}</p></div>'
            '</div>'
        )
    timeline_html += "</div></section>"
    st.markdown(timeline_html, unsafe_allow_html=True)

    features = [
        ("document", "Resume-Based AI Questions", "The AI analyzes your resume and generates relevant questions based on your background, projects, and experience."),
        ("video", "AI Video Interviews", "Practice through a video interview experience with an AI-powered interviewer."),
        ("message", "Text-Based Interviews", "Prefer typing your answers? Practice with the same interview experience in text mode."),
        ("clipboard", "Answer-by-Answer Feedback", "Understand how you performed on each answer and discover where you can improve."),
        ("chart", "Missing Skills Analysis", "Identify important skills that are missing from your resume for your selected job role."),
        ("spark", "Recommended Project", "Get one practical project recommendation that can help strengthen your resume and technical profile."),
    ]
    feature_html = """
    <section id="features" class="landing-section">
      <div class="section-heading">
        <h2>Everything You Need to Practice with Purpose</h2>
        <p>More than just interview questions. Get insights that help you take your next step.</p>
      </div>
      <div class="feature-grid">
    """
    for kind, title, description in features:
        feature_html += (
            '<article class="feature-card">'
            f'<span class="line-icon">{line_icon(kind)}</span>'
            f'<h3>{title}</h3><p>{description}</p>'
            '</article>'
        )
    feature_html += "</div></section>"
    st.markdown(feature_html, unsafe_allow_html=True)

    st.markdown("""
    <section id="scorecard" class="landing-section">
      <div class="score-grid">
        <div class="score-copy">
          <h2>Don't Just Practice. Understand Your Performance.</h2>
          <p>Every interview ends with actionable insights to help you improve.</p>
          <ul class="score-list">
            <li><span class="check">✓</span><span>Overall interview score</span></li>
            <li><span class="check">✓</span><span>Individual answer evaluation</span></li>
            <li><span class="check">✓</span><span>Strengths and improvement areas</span></li>
            <li><span class="check">✓</span><span>Missing skills</span></li>
            <li><span class="check">✓</span><span>Recommended next project</span></li>
          </ul>
        </div>
        <div class="score-dashboard" aria-label="Illustrative sample scorecard">
          <div class="score-header"><strong>Interview Scorecard</strong><span class="sample-tag">Illustrative sample</span></div>
          <div class="score-overview">
            <div class="score-circle"><div><strong>82</strong><span>out of 100</span></div></div>
            <div class="score-rows">
              <div class="score-row"><div>Q1 · Role fundamentals<small>Clear explanation with a relevant example.</small></div><b>9/10</b></div>
              <div class="score-row"><div>Q2 · Project decisions<small>Good detail; include measurable impact.</small></div><b>8/10</b></div>
              <div class="score-row"><div>Q3 · Technical trade-offs<small>Strong structure with more depth needed.</small></div><b>7/10</b></div>
            </div>
          </div>
          <div class="score-bottom">
            <div class="mini-panel"><strong>Missing skills</strong><span>Docker · SQL · Model deployment</span></div>
            <div class="mini-panel"><strong>Recommended project</strong><span>Build a small end-to-end resume analytics application.</span></div>
          </div>
        </div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown("""
    <section id="benefits" class="landing-section">
      <div class="section-heading">
        <h2>Built to Help You Move Forward.</h2>
      </div>
      <div class="benefit-grid">
        <div class="benefit"><strong>Personalized Practice</strong><p>Questions based on your resume and target role.</p></div>
        <div class="benefit"><strong>Flexible Interview Modes</strong><p>Choose video or text according to your preference.</p></div>
        <div class="benefit"><strong>Clear Improvement Areas</strong><p>Understand what you did well and what needs work.</p></div>
        <div class="benefit"><strong>Practical Next Steps</strong><p>Discover missing skills and a project to build next.</p></div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <section class="closing-cta landing-section">
      <div class="cta-heading">
        <h2>Your Next Opportunity Starts with Better Preparation.</h2>
        <p>Take a few minutes to practice, understand your strengths, and find out what you can improve before your next real interview.</p>
        <a class="cta-primary" href="{SIGNUP_URL}">Create Your Account <span aria-hidden="true">→</span></a>
        <a class="cta-secondary" href="{DEMO_URL}">Try Demo</a>
        <div class="cta-support">Choose your interview mode and start practicing.</div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    faq_items = [
        ("What is AI Interviewer?", "AI Interviewer is an AI-powered interview practice platform that helps students prepare for job interviews through personalized video or text interviews."),
        ("How does it generate interview questions?", "It uses your selected job role and uploaded resume to generate relevant interview questions."),
        ("Can I choose between video and text interviews?", "Yes. You can choose either a video interview with an AI interviewer or a text-based interview."),
        ("How long does an interview take?", "The interview is designed to take approximately five minutes."),
        ("What will I receive after the interview?", "You will receive an overall score, feedback on each answer, a list of missing skills, and one recommended project to build next."),
        ("Do I need interview experience to use this platform?", "No. The platform is designed for students and candidates who want to practice and improve their interview skills."),
    ]
    faq_html = """
    <section id="faq" class="landing-section">
      <div class="section-heading"><h2>Frequently Asked Questions</h2></div>
      <div class="faq-list">
    """
    for index, (question, answer) in enumerate(faq_items):
        open_tag = " open" if index == 0 else ""
        faq_html += f'<details name="ai-interview-faq"{open_tag}><summary>{question}</summary><p>{answer}</p></details>'
    faq_html += "</div></section>"
    st.markdown(faq_html, unsafe_allow_html=True)

    year = date.today().year
    footer_html = f"""
    <footer class="landing-footer">
      <div class="footer-grid">
        <div>
          <a class="brand" href="#home"><span class="brand-mark">{line_icon("spark")}</span><span>AI Interviewer</span></a>
          <p class="footer-description">Practice smarter. Improve faster. Interview with confidence.</p>
        </div>
        <div class="footer-links">
          <strong>Quick links</strong>
          <a href="#home">Home</a>
          <a href="#how-it-works">How It Works</a>
          <a href="#features">Features</a>
          <a href="#faq">FAQ</a>
        </div>
        <div class="footer-links">
          <strong>Interview</strong>
          <a href="{LOGIN_URL}">Log in</a>
          <a href="{SIGNUP_URL}">Create an account</a>
          <a href="{DEMO_URL}">Try Demo</a>
        </div>
      </div>
      <div class="copyright">© {year} AI Interviewer. All rights reserved.</div>
    </footer>
    """
    st.markdown(footer_html, unsafe_allow_html=True)


def show_auth_page(mode):
    st.markdown(get_auth_css(), unsafe_allow_html=True)
    st.markdown(
        f'<a href="?view=landing" class="auth-brand"><span class="auth-brand-mark">{line_icon("spark")}</span>'
        '<span>AI Interviewer</span></a>',
        unsafe_allow_html=True,
    )
    promo_column, form_column = st.columns([0.95, 1.05], gap="large")
    with promo_column:
        st.markdown(
            """
            <section class="auth-promo">
              <div class="auth-kicker">PRACTICE WITH PURPOSE</div>
              <h2>Walk into your next interview with confidence.</h2>
              <p>Turn your experience into clear, thoughtful answers with personalized interview practice.</p>
              <div class="auth-benefit"><span>✓</span><div>Questions tailored to your resume and target role</div></div>
              <div class="auth-benefit"><span>✓</span><div>Video or text practice, whenever you are ready</div></div>
              <div class="auth-benefit"><span>✓</span><div>Actionable feedback to help you improve</div></div>
            </section>
            """,
            unsafe_allow_html=True,
        )
    with form_column:
        with st.container(border=True):
            if mode == "signup":
                st.markdown('<h1 class="auth-form-title">Create your account</h1>', unsafe_allow_html=True)
                st.markdown('<p class="auth-form-subtitle">Start preparing for your next opportunity.</p>', unsafe_allow_html=True)
                with st.form("signup_form"):
                    full_name = st.text_input("Full name", max_chars=80)
                    email = st.text_input("Email address", max_chars=254)
                    password = st.text_input("Password", type="password", max_chars=128)
                    confirm_password = st.text_input("Confirm password", type="password", max_chars=128)
                    submitted = st.form_submit_button(
                        "Create account", type="primary", use_container_width=True
                    )
                if submitted:
                    if password != confirm_password:
                        st.error("Your passwords do not match.")
                    else:
                        try:
                            user = create_account(full_name, email, password)
                        except AuthError as error:
                            st.error(str(error))
                        else:
                            st.session_state["auth_user"] = user
                            st.session_state["demo_access"] = False
                            st.query_params["view"] = "dashboard"
                            st.rerun()
                st.markdown(
                    f'<div class="auth-switch">Already have an account? <a href="{LOGIN_URL}">Log in</a></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown('<h1 class="auth-form-title">Welcome back</h1>', unsafe_allow_html=True)
                st.markdown('<p class="auth-form-subtitle">Log in to continue your interview practice.</p>', unsafe_allow_html=True)
                with st.form("login_form"):
                    email = st.text_input("Email address", max_chars=254)
                    password = st.text_input("Password", type="password", max_chars=128)
                    submitted = st.form_submit_button(
                        "Log in", type="primary", use_container_width=True
                    )
                if submitted:
                    user = verify_credentials(email, password)
                    if user is None:
                        st.error("We couldn't log you in with that email and password.")
                    else:
                        st.session_state["auth_user"] = user
                        st.session_state["demo_access"] = False
                        st.query_params["view"] = "dashboard"
                        st.rerun()
                st.markdown(
                    f'<div class="auth-switch">New here? <a href="{SIGNUP_URL}">Create an account</a></div>',
                    unsafe_allow_html=True,
                )
            st.markdown('<div class="auth-note">Your password is securely hashed and never stored as plain text.</div>', unsafe_allow_html=True)
            if st.button("Try Demo", use_container_width=True):
                start_demo()


def start_demo():
    st.session_state.clear()
    st.session_state["auth_user"] = None
    st.session_state["demo_access"] = True
    st.query_params["view"] = "dashboard"
    st.rerun()


# Initialize the session and return to the welcome screen.
def start_over():
    auth_user = st.session_state.get("auth_user")
    demo_access = st.session_state.get("demo_access", False)
    st.session_state.clear()
    st.session_state["auth_user"] = auth_user
    st.session_state["demo_access"] = demo_access
    st.session_state["step"] = "name"
    st.session_state["chat"] = []
    st.session_state["minutes_left"] = None
    st.session_state["minutes_checked"] = False
    st.rerun()


# Set up the shared, responsive application canvas.
st.set_page_config(page_title="AI Interviewer", layout="wide")


# Route account, guest demo, and landing views before entering the interview flow.
landing_view = st.query_params.get("view", "landing")
if landing_view == "demo":
    start_demo()
if landing_view in ("login", "signup"):
    show_auth_page(landing_view)
    st.stop()
if landing_view != "dashboard":
    show_landing_page()
    st.stop()
if not st.session_state.get("auth_user") and not st.session_state.get("demo_access"):
    st.query_params["view"] = "login"
    show_auth_page("login")
    st.stop()


# Show the short privacy line at the bottom of the resume screen.
def show_privacy_line():
    st.caption("Your resume text is sent to an AI service to write your questions. This app does not store it anywhere.")


def show_alisha_message(text):
    with st.chat_message("assistant", avatar=ALISHA_AVATAR_URL):
        st.markdown('<div class="chat-author">Alisha</div>', unsafe_allow_html=True)
        st.write(text)


def show_candidate_message(text):
    candidate_name = st.session_state.get("name", "You")
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(
            f'<div class="chat-author">{escape(candidate_name)}</div>',
            unsafe_allow_html=True,
        )
        st.write(text)


# Render the chat messages already stored in this session.
def show_chat():
    for item in st.session_state["chat"]:
        if item["who"] == "assistant":
            show_alisha_message(item["text"])
        else:
            show_candidate_message(item["text"])


def show_alisha_typing():
    typing = st.empty()
    typing.markdown(
        f"""
        <div class="alisha-typing" role="status" aria-label="Alisha is typing">
          <img src="{ALISHA_AVATAR_URL}" alt="">
          <span><strong>Alisha</strong> is typing
            <span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span>
          </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(1)
    return typing


def show_dashboard_header():
    st.markdown(get_dashboard_css(), unsafe_allow_html=True)
    brand_column, profile_column, start_column, logout_column = st.columns(
        [1.5, 2.4, 1.1, 1.1]
    )
    with brand_column:
        st.markdown(
            f'<div class="dashboard-brand"><span class="dashboard-brand-mark">'
            f'{line_icon("spark")}</span><span>AI Interviewer</span></div>',
            unsafe_allow_html=True,
        )
    with profile_column:
        user = st.session_state.get("auth_user")
        display_name = user["full_name"] if user else "Demo guest"
        account_detail = user["email"] if user else "Guest demo access"
        initial = escape(display_name[:1].upper() or "U")
        st.markdown(
            f'<div class="dashboard-profile"><span class="profile-initial">{initial}</span>'
            f'<div class="profile-copy"><strong>{escape(display_name)}</strong>'
            f'<span>{escape(account_detail)}</span></div></div>',
            unsafe_allow_html=True,
        )
    if st.session_state["step"] != "name":
        start_column.button(
            "Start over",
            key="dashboard_start_over",
            on_click=start_over,
            icon=":material/restart_alt:",
            use_container_width=True,
        )
    if logout_column.button(
        "Log out",
        key="logout_button",
        icon=":material/logout:",
        use_container_width=True,
    ):
        st.session_state.clear()
        st.query_params["view"] = "landing"
        st.rerun()
    st.markdown('<div class="dashboard-divider"></div>', unsafe_allow_html=True)


# Check avatar minutes once for this browser session.
def check_minutes_once():
    if not st.session_state["minutes_checked"]:
        with st.spinner("Checking free avatar minutes..."):
            try:
                st.session_state["minutes_left"] = get_minutes_left()
            except Exception:
                st.session_state["minutes_left"] = None
        st.session_state["minutes_checked"] = True


# Show the Welcome and name screen.
def show_name_screen():
    st.title("Practice for your next interview")
    st.markdown(
        '<p class="dashboard-intro">A focused, personalized practice session to help you '
        'show up with confidence.</p>',
        unsafe_allow_html=True,
    )
    check_minutes_once()
    minutes = st.session_state["minutes_left"]
    if isinstance(minutes, (int, float)) and not isinstance(minutes, bool):
        display_minutes = int(minutes)
        st.write(f"Free avatar minutes left this month: {display_minutes}")
        if display_minutes < 2:
            st.warning("The free avatar minutes for this month are used up. You can still practise in Text mode.")
    else:
        st.write("Free avatar minutes left this month: unknown")
    show_alisha_message("Hi, I'm Alisha, your AI interviewer. What should I call you?")
    show_chat()
    name = st.chat_input("Type your name and press Enter", key="name_input")
    if name is not None:
        if not name.strip():
            st.error("Please type your name so I know what to call you.")
        else:
            st.session_state["name"] = clean_one_line(name, 40)
            st.session_state["chat"].append({"who": "user", "text": st.session_state["name"]})
            st.session_state["step"] = "role"
            st.rerun()


# Show the role screen.
def show_role_screen():
    st.title("Let's tailor your practice")
    st.markdown(
        '<p class="dashboard-intro">Your target role helps Alisha make the practice relevant.</p>',
        unsafe_allow_html=True,
    )
    show_chat()
    name = st.session_state["name"]
    show_alisha_message(f"Nice to meet you, {name}! Which role are you preparing for?")
    st.write("For example: AI Engineer, Software Developer")
    role = st.chat_input("Type the role, for example AI Engineer", key="role_input")
    if role is not None:
        if not role.strip():
            st.error("Please type the role you are applying for.")
        else:
            st.session_state["role"] = clean_one_line(role, 60)
            st.session_state["chat"].append({
                "who": "assistant",
                "text": f"Nice to meet you, {st.session_state['name']}! Which role are you preparing for?",
            })
            st.session_state["chat"].append({"who": "user", "text": st.session_state["role"]})
            st.session_state["step"] = "resume"
            st.rerun()


# Read the uploaded PDF and generate the three questions.
def show_resume_screen():
    st.title("Add your resume")
    st.markdown(
        '<p class="dashboard-intro">Alisha will use your experience to prepare personalized '
        'questions. Your resume is not stored by this app.</p>',
        unsafe_allow_html=True,
    )
    show_chat()
    show_alisha_message("Great. Upload your resume as a PDF and I'll prepare your questions.")
    uploaded = st.file_uploader("Upload your resume (PDF only, up to 5 MB)", type=["pdf"])
    continue_button = st.button("Continue", disabled=uploaded is None)
    if continue_button:
        try:
            with st.spinner("Reading your resume..."):
                st.session_state["resume_text"] = read_resume(uploaded)
        except Exception as e:
            st.error(str(e))
            st.stop()
        try:
            typing = show_alisha_typing()
            try:
                st.session_state["questions"] = make_questions(
                    st.session_state["role"], st.session_state["resume_text"]
                )
            finally:
                typing.empty()
        except Exception as e:
            st.error(str(e))
            if st.button("Try again", key="questions_try_again"):
                try:
                    typing = show_alisha_typing()
                    try:
                        st.session_state["questions"] = make_questions(
                            st.session_state["role"], st.session_state["resume_text"]
                        )
                    finally:
                        typing.empty()
                    st.session_state["chat"].append({
                        "who": "assistant",
                        "text": f"Your three personalized questions are ready, {st.session_state['name']}.",
                    })
                    st.session_state["step"] = "choose"
                    st.rerun()
                except Exception as retry_error:
                    st.error(str(retry_error))
            st.stop()
        st.session_state["chat"].append({
            "who": "assistant",
            "text": f"Your three personalized questions are ready, {st.session_state['name']}.",
        })
        st.session_state["step"] = "choose"
        st.rerun()
    show_privacy_line()


# Let the user choose a video or text interview.
def show_choose_screen():
    show_chat()
    with st.chat_message("assistant", avatar=ALISHA_AVATAR_URL):
        st.markdown('<div class="chat-author">Alisha</div>', unsafe_allow_html=True)
        st.write("Here are your three personalized questions:")
        for index, question in enumerate(st.session_state["questions"], start=1):
            st.markdown(f"**Question {index}**")
            st.write(question)
    show_alisha_message("How would you like to practice with me?")
    video_column, text_column = st.columns(2)
    minutes = st.session_state["minutes_left"]
    too_few = isinstance(minutes, (int, float)) and not isinstance(minutes, bool) and minutes < 2
    with video_column:
        start_video = st.button("Start video interview", disabled=too_few, type="primary")
        st.caption("Uses up to 2 free avatar minutes. Allow your microphone when the browser asks.")
        if too_few:
            st.error("The free avatar minutes for this month are used up. You can still practise in Text mode.")
        if start_video:
            try:
                with st.spinner("Getting your video interviewer ready..."):
                    agent_id = create_interviewer(
                        st.session_state["name"],
                        st.session_state["role"],
                        st.session_state["questions"],
                    )
                st.session_state["agent_id"] = agent_id
                st.session_state["mode"] = "video"
                st.session_state["step"] = "video"
                st.rerun()
            except Exception as e:
                st.error(str(e))
    with text_column:
        if st.button("Use text mode"):
            st.session_state["mode"] = "text"
            st.session_state["step"] = "text"
            st.rerun()
        st.caption("Same 3 questions, but you type your answers.")


# Embed the Beyond Presence video interview.
def show_video_screen():
    st.title(f"Your interview, {st.session_state['name']}")
    st.write("Allow your microphone when your browser asks. The interviewer will greet you and ask 3 short questions, one at a time. Speak your answer, then wait for the next question. The interview lasts about 90 seconds and ends by itself after at most 2 minutes.")
    agent_id = st.session_state["agent_id"]
    frame_html = (
        f'<iframe src="https://bey.chat/{agent_id}" '
        'allow="camera; microphone; fullscreen" allowfullscreen '
        'style="width:100%; height:600px; border:none; border-radius:12px;"></iframe>'
    )
    st.components.v1.html(frame_html, height=620)
    st.link_button("Video not showing? Open it in a new tab", f"https://bey.chat/{agent_id}")
    if st.button("I finished the interview", type="primary"):
        st.session_state["step"] = "scoring"
        st.rerun()


# Show three answer boxes for text mode.
def show_text_screen():
    st.title(f"Practice for {st.session_state['role']}")
    st.markdown(
        '<p class="dashboard-intro">Answer each question in a few sentences. Alisha will '
        'review your responses when you submit.</p>',
        unsafe_allow_html=True,
    )
    answers = []
    for index, question in enumerate(st.session_state["questions"], start=1):
        st.markdown(f"**Question {index} of 3: {question}**")
        answers.append(st.text_area("Type your answer here", height=150, key=f"answer_{index}", label_visibility="hidden"))
    if st.button("Submit my answers", type="primary"):
        if not any(answer.strip() for answer in answers):
            st.error("Please answer at least one question before submitting.")
        else:
            st.session_state["answers"] = [answer.strip() for answer in answers]
            st.session_state["step"] = "scoring"
            st.rerun()


# Format text answers and collect or build the conversation for scoring.
def build_conversation_for_scoring():
    if st.session_state["mode"] == "text":
        lines = []
        for index, (question, answer) in enumerate(
            zip(st.session_state["questions"], st.session_state["answers"]), start=1
        ):
            lines.append(f"Question {index}: {question} Answer {index}: {answer}")
        return "\n".join(lines)
    return get_conversation_text(st.session_state["agent_id"])


# Collect a video transcript and send all answers to Groq for scoring.
def show_scoring_screen():
    if st.session_state["mode"] == "video":
        try:
            with st.spinner("Collecting what was said in your interview..."):
                conversation = build_conversation_for_scoring()
        except Exception as e:
            message = str(e)
            st.error(message)
            if message == "I didn't hear any answers in the interview. You can try the video interview again or use Text mode.":
                if st.button("Try the video interview again"):
                    st.session_state["step"] = "choose"
                    st.rerun()
            else:
                if st.button("Try again", key="transcript_try_again"):
                    st.rerun()
            if st.button("Use text mode", key="scoring_text_mode"):
                st.session_state["mode"] = "text"
                st.session_state["step"] = "text"
                st.rerun()
            st.stop()
    else:
        conversation = build_conversation_for_scoring()
    try:
        typing = show_alisha_typing()
        try:
            result = score_interview(
                st.session_state["role"],
                st.session_state["resume_text"],
                st.session_state["questions"],
                conversation,
            )
        finally:
            typing.empty()
        st.session_state["result"] = result
        st.session_state["step"] = "scorecard"
        st.rerun()
    except Exception as e:
        st.error(str(e))
        if st.button("Try again", key="scoring_try_again"):
            st.rerun()
        st.stop()


# Render the saved scorecard and offer a clean restart.
def show_scorecard_screen():
    st.title("Your interview scorecard")
    st.write(f"{st.session_state['name']} · {st.session_state['role']}")
    result = st.session_state["result"]
    left, right = st.columns(2)
    left.metric("Interview score", f"{result['interview_score']} / 100")
    right.metric("Resume fit for this role", f"{result['resume_fit_percent']}%")
    st.subheader("How you did, question by question")
    for index, answer in enumerate(result["answers"], start=1):
        with st.expander(f"Q{index}: {answer['question']}  ·  {answer['score']}/10"):
            st.write("What you said:")
            st.write(answer["summary"])
            st.write("What was missing:")
            if answer["missing"]:
                for point in answer["missing"]:
                    st.write(f"- {point}")
            else:
                st.write("Nothing important was missing.")
    st.subheader("Skills missing from your resume")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")
    st.subheader("One project to add to your resume")
    st.info(result["project_idea"])
    if st.button("Start a new interview", type="primary"):
        start_over()


# Initialize missing session values safely.
if "step" not in st.session_state:
    st.session_state["step"] = "name"
if "chat" not in st.session_state:
    st.session_state["chat"] = []
if "minutes_left" not in st.session_state:
    st.session_state["minutes_left"] = None
if "minutes_checked" not in st.session_state:
    st.session_state["minutes_checked"] = False

show_dashboard_header()

# Run only the requested screen and keep unexpected Python errors friendly.
try:
    current_step = st.session_state["step"]
    if current_step == "name":
        show_name_screen()
    elif current_step == "role":
        show_role_screen()
    elif current_step == "resume":
        show_resume_screen()
    elif current_step == "choose":
        show_choose_screen()
    elif current_step == "video":
        show_video_screen()
    elif current_step == "text":
        show_text_screen()
    elif current_step == "scoring":
        show_scoring_screen()
    elif current_step == "scorecard":
        show_scorecard_screen()
except Exception:
    st.error("Something went wrong. Please click Start over and try again.")
