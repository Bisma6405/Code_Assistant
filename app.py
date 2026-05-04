# app.py - FINAL VERSION WITH PERSISTENT CHAT & FOLLOW-UPS
import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path

# 🌐 PAGE CONFIGURATION
st.set_page_config(page_title="Python Code Assistant 🐍", page_icon="🐍", layout="wide", initial_sidebar_state="expanded",
                   menu_items=None)

# 🔑 GROQ API INIT
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path, override=True)
API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("GROK_API_KEY") or st.secrets.get("GROQ_API_KEY") or st.secrets.get(
    "GROK_API_KEY")

if API_KEY and len(API_KEY.strip()) > 10:
    try:
        groq_client = Groq(api_key=API_KEY.strip())
        groq_client.models.list()
    except Exception as e:
        st.error(f"❌ Groq API Error: {str(e)}")
        groq_client = None
else:
    groq_client = None

# 🧠 SESSION STATE
if "selected_module" not in st.session_state: st.session_state.selected_module = "error_fixer"
if "chat_history" not in st.session_state: st.session_state.chat_history = {}
if "previous_chats" not in st.session_state: st.session_state.previous_chats = []

#  MODULES CONFIG
modules_dict = {
    "error_fixer": ("🔧", "Error Fixer"), "code_generator": ("🤖", "Code Generator"),
    "code_improver": ("✨", "Code Improver"), "ui_builder": ("🎨", "UI Builder"),
    "dependency_helper": ("📦", "Dependency Helper"), "refactoring": ("🔄", "Refactoring"),
    "security_auditor": ("🔒", "Security Auditor"), "code_roaster": ("🔥", "Code Roaster")
}
module_names = {k: v[1] for k, v in modules_dict.items()}

# 🎨 UI STYLING
CUSTOM_CSS = """
<style>
:root { --bg-primary: #0b0f19; --bg-sidebar: #111827; --bg-glass: rgba(15, 23, 42, 0.65); --bg-card: rgba(30, 41, 59, 0.55); --accent: #3b82f6; --accent-hover: #2563eb; --text-main: #e2e8f0; --text-muted: #94a3b8; --border: rgba(148, 163, 184, 0.18); --shadow: 0 10px 40px rgba(0, 0, 0, 0.5); }
.stApp { background: radial-gradient(circle at 15% 0%, #1e1b4b 0%, #0f172a 40%, #020617 100%); color: var(--text-main); font-family: 'Inter', system-ui, -apple-system, sans-serif; }
.main-header { font-size: 1.8rem; font-weight: 700; background: linear-gradient(135deg, #38bdf8, #8b5cf6); -webkit-background-clip: text; background-clip: text; color: transparent; margin-bottom: 0.5rem; }
[data-testid="stSidebar"] { background: var(--bg-sidebar); border-right: 1px solid var(--border); }
.sidebar-header { padding: 1rem; border-bottom: 1px solid var(--border); margin-bottom: 1rem; }
.sidebar-module { padding: 0.75rem 1rem; margin: 0.25rem 0; border-radius: 8px; cursor: pointer; transition: all 0.2s; color: var(--text-muted); font-weight: 500; }
.sidebar-module:hover { background: rgba(59, 130, 246, 0.1); color: var(--text-main); }
.sidebar-module.active { background: var(--accent); color: white; }
.chat-container { height: calc(100vh - 200px); overflow-y: auto; padding: 1rem; background: var(--bg-glass); border-radius: 12px; border: 1px solid var(--border); backdrop-filter: blur(16px); margin-bottom: 1rem; }
.chat-container [data-testid="stChatMessage"] { margin-bottom: 1rem; animation: fadeIn 0.3s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.stChatMessage { border-radius: 12px; padding: 0.8rem 1rem; max-width: 85%; }
.stChatMessage .stAvatar { width: 36px; height: 36px; border-radius: 50%; background: var(--bg-card); }
.input-container { position: sticky; bottom: 0; background: var(--bg-glass); padding: 1rem; border-top: 1px solid var(--border); border-radius: 12px; backdrop-filter: blur(16px); }
.stChatInput { background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px; }
.stChatInput input { color: var(--text-main) !important; background: transparent !important; }
.stChatInput button { background: var(--accent) !important; border-radius: 8px !important; }
.stButton > button { background: linear-gradient(135deg, var(--accent), #8b5cf6) !important; color: white !important; font-weight: 600 !important; border: none !important; border-radius: 10px !important; transition: transform 0.2s, box-shadow 0.2s !important; }
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(59,130,246,0.45) !important; }
.clear-btn { background: rgba(239, 68, 68, 0.15) !important; color: #f87171 !important; border: 1px solid rgba(239,68,68,0.3) !important; font-size: 0.85rem; padding: 0.4rem 0.8rem; }
.clear-btn:hover { background: rgba(239, 68, 68, 0.25) !important; }
::-webkit-scrollbar { width: 7px; height: 7px; } ::-webkit-scrollbar-track { background: transparent; } ::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; } ::-webkit-scrollbar-thumb:hover { background: #475569; }
.stCodeBlock { border-radius: 10px; background: #0f172a !important; border: 1px solid var(--border) !important; }
@media (max-width: 768px) { .chat-container { height: calc(100vh - 180px); } }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# 📱 SIDEBAR
with st.sidebar:
    st.markdown('<div class="sidebar-header">', unsafe_allow_html=True)
    st.markdown('<div class="main-header">🐍 Code Assistant</div>', unsafe_allow_html=True)
    st.caption("Powered by Groq AI")
    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        if st.session_state.chat_history.get(st.session_state.selected_module):
            chat_name = f"Chat {len(st.session_state.previous_chats) + 1}"
            st.session_state.previous_chats.append({"name": chat_name, "module": st.session_state.selected_module,
                                                    "history": st.session_state.chat_history[
                                                        st.session_state.selected_module].copy()})
        st.session_state.chat_history[st.session_state.selected_module] = []
        st.rerun()

    st.divider()
    st.markdown("### 📚 Modules")
    for key, (icon, name) in modules_dict.items():
        if st.button(f"{icon} {name}", key=key, use_container_width=True):
            st.session_state.selected_module = key
            if key not in st.session_state.chat_history: st.session_state.chat_history[key] = []
            st.rerun()

    st.divider()
    if groq_client:
        st.success("✅ Groq API Connected", icon="🔌")
        st.caption(f"Key: ••••{API_KEY[-4:]}")
    else:
        st.warning("⚠️ API Key not set", icon="⚙️")

    st.divider()
    st.markdown("### 📜 Previous Chats")
    if st.session_state.previous_chats:
        for idx, chat in enumerate(reversed(st.session_state.previous_chats)):
            if st.button(f"💬 {chat['name']}\n📁 {module_names.get(chat['module'], '?')} • {len(chat['history'])} msgs",
                         key=f"prev_{idx}", use_container_width=True, type="secondary"):
                st.session_state.selected_module = chat["module"]
                st.session_state.chat_history[chat["module"]] = chat["history"].copy()
                st.rerun()
        if st.button("🗑️ Clear All", key="clear_all_hist", use_container_width=True):
            st.session_state.previous_chats = []
            st.rerun()
    else:
        st.caption("No previous chats yet")

# 🎯 MAIN AREA
current_module = st.session_state.selected_module
if current_module not in st.session_state.chat_history:
    st.session_state.chat_history[current_module] = []

# 🧩 CODE GENERATOR
if current_module == "code_generator":
    import modules.code_generator as cg

    # Initialize generator state safely
    if "gen_phase" not in st.session_state: st.session_state.gen_phase = "start"
    if "gen_history" not in st.session_state: st.session_state.gen_history = []
    if "gen_mcqs" not in st.session_state: st.session_state.gen_mcqs = []
    if "gen_answers" not in st.session_state: st.session_state.gen_answers = {}

    st.markdown(f"## 🤖 {module_names[current_module]}")
    st.caption("Describe project → Get custom questions → Instant code & follow-ups!")

    # 💬 CHAT CONTAINER (Always visible)
    with st.container():
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for msg in st.session_state.gen_history:
            with st.chat_message(msg["role"], avatar="🐍" if msg["role"] == "assistant" else "👤"):
                st.markdown(msg["content"])
        st.markdown('</div>', unsafe_allow_html=True)

    # ⌨️ INPUT AREA (Always visible at bottom)
    st.markdown('<div class="input-container">', unsafe_allow_html=True)

    if st.session_state.gen_phase == "start":
        prompt = st.chat_input("Describe what you want to build...", key="gen_input_start")
        if prompt:
            st.session_state.gen_history.append({"role": "user", "content": prompt})
            with st.spinner("🧠 Generating custom questions..."):
                mcqs = cg.generate_dynamic_questions(prompt, groq_client)
                if mcqs:
                    st.session_state.gen_mcqs = mcqs
                    st.session_state.gen_answers = {}
                    st.session_state.gen_phase = "mcq"
                    mcq_text = "❓ **Please answer these 3 questions by clicking the buttons below:**\n\n"
                    for i, q in enumerate(mcqs):
                        mcq_text += f"**{i + 1}. {q['question']}**\n"
                    st.session_state.gen_history.append({"role": "assistant", "content": mcq_text})
                    st.rerun()
                else:
                    st.session_state.gen_history.append(
                        {"role": "assistant", "content": "❌ Failed to generate questions. Please try again."})
                    st.rerun()

    elif st.session_state.gen_phase == "mcq":
        all_answered = True
        for i, q in enumerate(st.session_state.gen_mcqs):
            st.markdown(f"**{i + 1}. {q['question']}**")
            cols = st.columns(2)
            for j, opt in enumerate(q['options']):
                with cols[j % 2]:
                    is_sel = st.session_state.gen_answers.get(q['answer_key']) == opt
                    if st.button(opt, key=f"mcq_btn_{i}_{j}", type="primary" if is_sel else "secondary",
                                 use_container_width=True):
                        st.session_state.gen_answers[q['answer_key']] = opt
                        st.rerun()
            if q['answer_key'] not in st.session_state.gen_answers:
                all_answered = False

        if all_answered:
            st.success("✅ All answered! Generating code...")
            ans_text = "✅ **Selections:**\n" + "\n".join(
                [f"- {k}: {v}" for k, v in st.session_state.gen_answers.items()])
            st.session_state.gen_history.append({"role": "user", "content": ans_text})

            with st.spinner("🛠️ Building production code..."):
                last_user_prompt = next((m["content"] for m in reversed(st.session_state.gen_history) if
                                         m["role"] == "user" and not m["content"].startswith("✅")), "")
                code = cg.generate_final_code(last_user_prompt, st.session_state.gen_answers, groq_client)
                st.session_state.gen_history.append({"role": "assistant", "content": code})
                st.session_state.gen_phase = "chat"
                st.rerun()

        if st.button("🔄 Start Over", key="reset_mcq_phase"):
            st.session_state.gen_phase = "start"
            st.session_state.gen_history = []
            st.session_state.gen_mcqs = []
            st.session_state.gen_answers = {}
            st.rerun()

    elif st.session_state.gen_phase == "chat":
        prompt = st.chat_input("Ask follow-ups, request changes, or debug...", key="gen_input_chat")
        if prompt:
            st.session_state.gen_history.append({"role": "user", "content": prompt})
            with st.spinner("🧠 Refining..."):
                response = cg.handle_followup(prompt, st.session_state.gen_history, groq_client)
                st.session_state.gen_history.append({"role": "assistant", "content": response})
            st.rerun()

        if st.button("🆕 Start New Project", key="new_proj_btn", use_container_width=True):
            st.session_state.gen_phase = "start"
            st.session_state.gen_history = []
            st.session_state.gen_mcqs = []
            st.session_state.gen_answers = {}
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# 💬 OTHER MODULES
else:
    prompts = {
        "error_fixer": "Paste broken code. I'll fix syntax/runtime errors and explain what went wrong.",
        "code_improver": "Share working code. I'll optimize it, add type hints, PEP-8 compliance, and docstrings.",
        "ui_builder": "Describe your interface. I'll generate Streamlit, HTML/CSS, or Gradio UI code instantly.",
        "dependency_helper": "List your needs. I'll generate requirements.txt, pyproject.toml, Dockerfiles, and setup guides.",
        "refactoring": "Share procedural or messy code. I'll convert it to OOP, apply patterns, and reduce complexity.",
        "security_auditor": "Paste code. I'll scan for vulnerabilities, hardcoded secrets, and suggest secure alternatives.",
        "code_roaster": "Submit code. I'll give brutally honest, educational feedback to improve your coding habits."
    }
    st.markdown(f"## {modules_dict[current_module][0]} {module_names[current_module]}")
    st.caption(prompts.get(current_module, ""))

    col1, col2 = st.columns([5, 1])
    with col2:
        if st.button("🗑️ Clear Chat", key=f"clear_{current_module}"):
            st.session_state.chat_history[current_module] = []
            st.rerun()

    with st.container():
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for msg in st.session_state.chat_history[current_module]:
            with st.chat_message(msg["role"], avatar="🐍" if msg["role"] == "assistant" else "👤"):
                st.markdown(msg["content"])
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    if prompt := st.chat_input("Type your code, question, or request...", key=f"input_{current_module}"):
        st.session_state.chat_history[current_module].append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)
        with st.chat_message("assistant", avatar="🐍"):
            with st.spinner("🧠 Analyzing..."):
                try:
                    if current_module == "error_fixer":
                        import modules.error_fixer as ef

                        response_text = ef.fix_code(prompt, groq_client)
                    elif current_module == "code_improver":
                        import modules.code_improver as ci

                        response_text = ci.improve_code(prompt, groq_client)
                    else:
                        response_text = f"🛠️ **{module_names[current_module]}** module is under development.\n\nSwitch to Error Fixer, Code Generator, or Code Improver for live features."

                    st.markdown(response_text)
                    st.session_state.chat_history[current_module].append(
                        {"role": "assistant", "content": response_text})
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown(
    '<p style="text-align:center; color:#64748b; font-size:0.8rem; margin-top:1rem;">© 2026 Python Code Assistant • Built with Streamlit & Groq AI • by Bisma Javaid</p>',
    unsafe_allow_html=True)