import asyncio
import os
import sqlite3
import uuid

import discord
from discord import app_commands
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from app.core.config import ROOT
from app.agent.graph import build_select_graph, build_post_graph

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
OWNER_ID = int(os.getenv("DISCORD_OWNER_ID", "0"))

(ROOT / "data").mkdir(exist_ok=True)
conn = sqlite3.connect(ROOT / "data" / "checkpoints.db", check_same_thread=False)
select_graph = build_select_graph()
post_graph = build_post_graph(SqliteSaver(conn))


def allowed(interaction: discord.Interaction) -> bool:
    return OWNER_ID == 0 or interaction.user.id == OWNER_ID


def approval_text(p: dict) -> str:
    flags = "\n".join(f"- {f}" for f in p["flags"]) or "none"
    msg = (
        f"📝 **Approval needed**\n"
        f"**Topic:** {p['topic']}\n"
        f"**Critic score:** {p['score']} | **Drafts:** {p['drafts']}\n"
        f"**Flags:**\n{flags}\n\n"
        f"```\n{p['post']}\n```"
    )
    return msg[:1990]


async def resume(config: dict, payload: dict) -> dict:
    return await asyncio.to_thread(post_graph.invoke, Command(resume=payload), config)


async def send_final(channel_or_followup, result: dict):
    status = result.get("approval", "")
    if status.startswith("approved"):
        text = (f"✅ **Approved.** Copy and post on LinkedIn:\n"
                f"```\n{result['final_post']}\n```")
    else:
        text = "❌ **Rejected.** Is topic ko dobara nahi chunenge."
    await channel_or_followup.send(text[:1990])


class EditModal(discord.ui.Modal, title="Edit post"):
    def __init__(self, config: dict, current: str):
        super().__init__()
        self.config = config
        self.text = discord.ui.TextInput(
            label="Post", style=discord.TextStyle.paragraph,
            default=current[:3000], max_length=3000,
        )
        self.add_item(self.text)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer()
        result = await resume(self.config, {"action": "edit", "text": self.text.value})
        await send_final(interaction.followup, result)


class ApprovalView(discord.ui.View):
    def __init__(self, config: dict, post: str):
        super().__init__(timeout=None)
        self.config = config
        self.post = post

    async def _finish(self, interaction, action):
        await interaction.response.defer()
        await interaction.message.edit(view=None)          # buttons hata do
        result = await resume(self.config, {"action": action})
        await send_final(interaction.followup, result)

    @discord.ui.button(label="Approve", style=discord.ButtonStyle.success, emoji="✅")
    async def approve(self, interaction, button):
        if not allowed(interaction):
            return await interaction.response.send_message("Not allowed.", ephemeral=True)
        await self._finish(interaction, "approve")

    @discord.ui.button(label="Edit", style=discord.ButtonStyle.primary, emoji="✏️")
    async def edit(self, interaction, button):
        if not allowed(interaction):
            return await interaction.response.send_message("Not allowed.", ephemeral=True)
        await interaction.response.send_modal(EditModal(self.config, self.post))

    @discord.ui.button(label="Reject", style=discord.ButtonStyle.danger, emoji="❌")
    async def reject(self, interaction, button):
        if not allowed(interaction):
            return await interaction.response.send_message("Not allowed.", ephemeral=True)
        await self._finish(interaction, "reject")


class Bot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


bot = Bot()


@bot.tree.command(name="trend", description="Pick today's trending topic and draft a LinkedIn post")
async def trend_cmd(interaction: discord.Interaction):
    if not allowed(interaction):
        return await interaction.response.send_message("Not allowed.", ephemeral=True)
    await interaction.response.defer(thinking=True)

    try:
        sel = await asyncio.to_thread(select_graph.invoke, {})
        topic = sel.get("selected_topic")
        if not topic:
            return await interaction.followup.send(
                f"Koi safe topic nahi mila. {sel.get('errors') or ''}"[:1900])

        config = {"configurable": {"thread_id": f"post-{uuid.uuid4().hex[:8]}"}}
        result = await asyncio.to_thread(
            post_graph.invoke, {"selected_topic": topic}, config)

        if "__interrupt__" in result:
            p = result["__interrupt__"][0].value
            await interaction.followup.send(
                approval_text(p), view=ApprovalView(config, p["post"]))
        else:
            await interaction.followup.send("Graph bina approval ke khatam hua, logs dekhein.")
    except Exception as e:
        print(f"[Bot] ERROR: {type(e).__name__}: {e}")
        await interaction.followup.send(f"Error: {type(e).__name__}. Terminal logs dekhein.")


@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")


bot.run(TOKEN)