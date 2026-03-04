import streamlit as st
from auth import require_auth
from supabase_client import get_supabase_client, get_video_bucket_name
import uuid

def get_user_team_id(supabase, user_id):
    res = supabase.table("team_members").select("team_id").eq("user_id", user_id).limit(1).execute()
    if res.data:
        return res.data[0]["team_id"]
    return None

def main():
    user = require_auth()
    supabase = get_supabase_client()
    bucket = get_video_bucket_name()

    team_id = get_user_team_id(supabase, user["id"])
    if not team_id:
        st.info("You are not on a team yet.")
        return

    st.title("Upload Catcher Video")

    players = supabase.table("players").select("id,name").eq("team_id", team_id).execute().data
    if not players:
        st.info("Add players first.")
        return

    player_map = {p["name"]: p["id"] for p in players}
    player_name = st.selectbox("Player", list(player_map.keys()))
    player_id = player_map[player_name]

    category = st.selectbox("Category", ["receiving","blocking","throwing","hitting","other"])
    notes = st.text_area("Notes (optional)")
    file = st.file_uploader("Upload video", type=["mp4","mov","avi","mkv"])

    if st.button("Upload") and file:
        ext = file.name.split(".")[-1]
        path = f"{team_id}/{player_id}/{uuid.uuid4()}.{ext}"

        # upload to storage
        supabase.storage.from_(bucket).upload(path, file.getvalue())

        # record in DB
        supabase.table("videos").insert({
            "team_id": team_id,
            "player_id": player_id,
            "uploaded_by": user["id"],
            "category": category,
            "storage_path": path,
            "notes": notes,
        }).execute()

        st.success("Video uploaded.")

if __name__ == "__main__":
    main()