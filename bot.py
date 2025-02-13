import json
import logging
import os
from types import SimpleNamespace
import uuid
import re

from telegram import ForceReply, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from dotenv import load_dotenv
from openai import OpenAI

from zep_cloud.client import AsyncZep
from zep_cloud import Message

load_dotenv()

bot_token = os.getenv("BOT_TOKEN")
novita_api_key = os.getenv("NOVITA_API_KEY")
base_url = os.getenv("BASE_URL")
model = os.getenv("MODEL")
zep = AsyncZep(api_key=os.environ.get("ZEP_API_KEY"))
bot_name = os.getenv("BOT_NAME")

client = OpenAI(
    base_url=base_url,
    api_key=novita_api_key
)

# client = AsyncOpenAI(
#     api_key=os.getenv("OPENAI_API_KEY"),
# )

last_bot_message=""

# if you have content from a website to be scraped
# URL = "https://andriantam.com/"
# page = requests.get(URL)
# soup = BeautifulSoup(page.text, 'html.parser')

# print(soup)

def get_file(filename, filetype = 'text'):
    if filetype == 'text':
        try:
            from pathlib import Path
            file_data = Path(f'{filename}.txt').read_text()
            file_data = file_data.replace('\n', '')
            return file_data
        except:
            print('error in reading text')
            return 'no data available'
    elif filetype == 'json':
        try:
            with open(f'{filename}.json') as f:
                # data = json.load(f, object_hook=lambda d: SimpleNamespace(**d))
                data = json.load(f)
                print(data)
                return data
                
        except Exception as e:

            print('error reading json file')
            print(e)
    else:
        print('invalid file type')
    

def check_username_or_id(user):
    if user.username:
        user_id = user.username
    else:
        user_id=str(user.id)
    print(user_id)
    return user_id

def generate_session_id(user_id):
    return check_username_or_id(user_id)+"-"+str(uuid.uuid4())

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    session_id = generate_session_id(user)
    global user_name
    """Send a welcome message and initiate conversation when /start command is issued."""
    

    await update.message.reply_html(
        rf"Hi {user.mention_html()}! Nice to meet you! How can i help you? ☺️"
    )

    user_name = user.mention_html()

    user_name = re.search(r">(.*?)<", user_name).group(1)

    # Send a welcome photo message to the user
    # photo_url = "start_photo.png"
    # await context.bot.send_photo(chat_id=update.effective_chat.id, photo=photo_url)

    await zep.user.add(
        user_id=check_username_or_id(user),
        first_name=user_name,
    )

    context.user_data['user_id'] = check_username_or_id(user)
    context.user_data['user_name'] = user.first_name + " " + user.last_name
    context.user_data['session_id'] = session_id

    await zep.memory.add_session(
        user_id=check_username_or_id(user),
        session_id=context.user_data['session_id'],
    )

    await zep.memory.add(
    session_id=context.user_data['session_id'],
    messages=[Message(role_type="system", role="system", content=get_file('rules'))],
)
    
#     await zep.memory.add(
#     session_id=session_id,
#     messages=[Message(role_type="assistant", role=bot_name, content=get_file('facts'))],
# )
    
    # additional context to zep without loading openai
    # await zep.memory.add(
    #     session_id=session_id,
    #     messages=[Message(role_type="assistant", role="assistant", content=get_file('facts'))],
    # )
    graph_stuff = await zep.graph.add(
        data=str(get_file('facts', 'json')),
        user_id=check_username_or_id(user),
        type="json",
    )

async def send_reply(update: Update, memory, context) -> any:
    global last_bot_message
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    messages = [
            {"role": "system", "content": get_file('rules', 'text')},
            {"role": "system", "content": str(get_file('facts', 'json'))},
            {"role": "assistant", "content": last_bot_message},
            {"role": "system", "content": memory.context},
            {"role": "user", "content": update.message.text},
        ]

    response = client.chat.completions.create(
            model=model,
            messages=messages,
            # tools=tools,
        )
    

    llm_reply = response.choices[0].message.content
    await zep.memory.add(
        session_id=context.user_data['session_id'],
        messages=[Message(role_type="assistant", role=bot_name, content=llm_reply)],
    )
    last_bot_message=llm_reply
    await update.message.reply_text(llm_reply)

async def bot_reply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    print(context.user_data)
    print(update.effective_user)
    if not "session_id" in context.user_data:
        context.user_data['session_id'] = generate_session_id(update.effective_user)
    if not "user_id" in context.user_data:
        context.user_data['user_id'] = check_username_or_id(update.effective_user)

        # need to force user when user session ended
        try:
            await zep.memory.add_session(
            user_id=check_username_or_id(update.effective_user),
            session_id=context.user_data['session_id'],
        )
        except Exception as e: 
            print(e)
    if not "user_name" in context.user_data:
        context.user_data['user_name'] = update.effective_user.first_name + " " + update.effective_user.last_name
    

    """Generate and send a reply to the user with improved photo generation flow."""
    if update.message.text == "":
        return

    

    print(context.user_data['session_id'])

    await zep.memory.add(
    session_id=context.user_data['session_id'],
    messages=[Message(role_type="user", role=context.user_data['user_name'], content=update.message.text)],
)

    memory = await zep.memory.get(session_id=context.user_data['session_id'])
    message_text=update.message.text.lower()
    # if any(q in message_text for q in ["show me"]):
    #     # override chat manually
    # else:
        # await send_reply(update,memory, context)
    await send_reply(update,memory, context)

async def delete_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    global user_name
    user = update.effective_user
    user_name = user.mention_html()
    await zep.user.delete(check_username_or_id(user))
    await update.message.reply_html(
        rf"system message: profile deleted successfully. please /start"
    )



def main() -> None:
    """Start the bot."""
    app = Application.builder().token(bot_token).read_timeout(30).write_timeout(30).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("restart", delete_user))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot_reply))

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()