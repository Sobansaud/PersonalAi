# 🌐 Facebook Automation: User Guide (Step-by-Step)

Ab Facebook posting fully automated hai. Agar aapko Facebook per post karni hai, toh ye hai asan tarika:

---

### Step 1: Facebook Login (Aik bar zaroori hai)
AI ko aapka session save karne ki zaroorat hoti hai.
1. Command Prompt khulein aur ye command run karein:
   ```bash
   python -c "import asyncio; from skills.social_media_executor_v2 import SocialMediaPoster; p = SocialMediaPoster('.'); asyncio.run(p.post_to_facebook('Login check'))"
   ```
2. Browser khulega. Apna Facebook ID login karein.
3. Jab login ho jaye, toh browser close kar dein. Session `./session/facebook` mein save ho jayega.

---

### Step 2: Post Draft Banayein
Aap AI ko bol sakte hain post likhne ko, ya phir test ke liye ye script run karein:
1. Run: `python trigger_facebook_post.py`
2. File check karein: `/Pending_Approval` folder mein ek nayi file ban jayegi.

---

### Step 3: Approve & Post
AI kabhi bhi aapki ijazat ke bagair post nahi karega.
1. `/Pending_Approval` folder mein jayein.
2. Us file ko **cut** karein aur `/Approved` folder mein **paste** kar dein.

---

### Step 4: Master Orchestrator ka Kamal
1. Check karein ke `master_orchestrator.py` terminal mein chal raha hai.
2. Orchestrator har 5 second baad `/Approved` folder check karta hai.
3. Jaise hi usse file milegi, wo browser open karega, aapka text type karega, aur "Post" dabayega.
4. Post hone ke baad file khud-ba-khud `/Approved` se hat kar `/Done` folder mein chali jayegi.

---

### Troubleshooting (Agar masla ho)
- **Editor nahi mila?**: Kabhi kbar Facebook koi confirmation mangta hai, wo manual handle kar lein.
- **Error check**: Agar fail ho, toh `/Logs` folder mein `facebook_error.png` check karein ke screen per kiya aa raha tha.
