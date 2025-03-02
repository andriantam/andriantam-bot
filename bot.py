import asyncio
from functools import wraps
import json
import os
import time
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
fact_file = os.getenv("FACT_FILE")
rules_file = os.getenv("RULES_FILE")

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
                return data
                
        except Exception as e:

            print('error reading json file')
            print(e)
    else:
        print('invalid file type')
    

def check_username_or_id(user):
    if user.username:
        user_id = str(user.username) + '_' + str(user.id)
    else:
        user_id=str(user.id)
    return user_id

def generate_session_id(user_id):
    return check_username_or_id(user_id)+"-"+str(uuid.uuid4())

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print('1. started')
    # context.user_data['is_loading'] = True
    # context.user_data['timer_count'] = 0
    user = update.effective_user
    session_id = generate_session_id(user)
    global user_name
    """Send a welcome message and initiate conversation when /start command is issued."""
    

    await update.message.reply_html(
        rf"Hi {user.mention_html()}! Nice to meet you! Remember, I am only an AI chatbot so what I say may not be accurate. How may I help you?"
    )

    user_name = user.mention_html()

    user_name = re.search(r">(.*?)<", user_name).group(1)

    # Send a welcome photo message to the user
    # photo_url = "start_photo.png"
    # await context.bot.send_photo(chat_id=update.effective_chat.id, photo=photo_url)

    print('2. started and send to zep')
    await zep.user.add(
        user_id=check_username_or_id(user),
        first_name=user_name,
    )

    context.user_data['user_id'] = check_username_or_id(user)
    context.user_data['user_name'] = user.first_name
    context.user_data['session_id'] = session_id
    context.user_data['last_bot_message'] = ''

    await zep.memory.add_session(
        user_id=check_username_or_id(user),
        session_id=context.user_data['session_id'],
    )

    await zep.memory.add(
        session_id=context.user_data['session_id'],
        messages=[Message(role_type="system", role="system", content=get_file(rules_file))],
    )
    
#     await zep.memory.add(
#     session_id=session_id,
#     messages=[Message(role_type="assistant", role=bot_name, content=get_file(fact_file))],
# )
    
    # additional context to zep without loading openai
    # await zep.memory.add(
    #     session_id=session_id,
    #     messages=[Message(role_type="assistant", role="assistant", content=get_file(fact_file))],
    # )
    try:
        await zep.graph.add(
            data=str(get_file(fact_file, 'json')['main']),
            user_id=check_username_or_id(user),
            type="json",
        )

        await zep.graph.add(
            data=str(get_file(fact_file, 'json')['design themes']['enjoy']),
            user_id=check_username_or_id(user),
            type="json",
        )

        await zep.graph.add(
            data=str(get_file(fact_file, 'json')['design themes']['pure']),
            user_id=check_username_or_id(user),
            type="json",
        )

        await zep.graph.add(
            data=str(get_file(fact_file, 'json')['design themes']['living']),
            user_id=check_username_or_id(user),
            type="json",
        )

        await zep.graph.add(
            data=str(get_file(fact_file, 'json')['"professional partners, suppliers and raw materials brands"']),
            user_id=check_username_or_id(user),
            type="json",
        )
    except Exception as e:
        print(e)

    # await update.message.reply_html(
    #     rf"Loading..."
    # )

    # print(context.user_data)

    # while context.user_data['timer_count'] <= 5:
    #     time.sleep(10)
        
    #     if context.user_data['timer_count'] == 0:
    #         await update.message.reply_html(
    #             rf"Starting up Neural Network..."
    #         )
        
    #     if context.user_data['timer_count'] == 1:
    #         await update.message.reply_html(
    #             rf"[1/5] Establishing connection to Large Language Model..."
    #         )
        
    #     if context.user_data['timer_count'] == 2:
    #         await update.message.reply_html(
    #             rf"[2/5] Connecting to OpenAI..."
    #         )
    #     if context.user_data['timer_count'] == 3:
    #         await update.message.reply_html(
    #             rf"[3/5] Downloading bot scripts..."
    #         )
    #     if context.user_data['timer_count'] == 4:
    #         await update.message.reply_html(
    #             rf"[4/5] Downloading Facts Database..."
    #         )
    #     if context.user_data['timer_count'] == 5:
    #         await update.message.reply_html(
    #             rf"[5/5] Building Long Term Memory Graph Nodes..."
    #         )
    #     context.user_data['timer_count']+=1
    #     print(context.user_data['timer_count'])
    #     if context.user_data['timer_count'] >= 6:
    #         context.user_data['is_loading'] = False
    #         await update.message.reply_html(
    #             rf"Hi {user.mention_html()}! We are ready! How can I help you? "
    #         )

# async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
#     await setup_user(update,context)


# async def send_reply(update: Update, memory, context) -> any:
#     global last_bot_message
#     await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

#     print('6. compile message for openai')
#     messages = [
#             {"role": "system", "content": get_file(rules_file, 'text')},
#             {"role": "system", "content": str(get_file(fact_file, 'json'))},
#             {"role": "assistant", "content": last_bot_message},
#             {"role": "system", "content": memory.context},
#             {"role": "user", "content": update.message.text},
#         ]

#     print('7. hit openai')
#     response = client.chat.completions.create(
#             model=model,
#             messages=messages,
#             # tools=tools,
#         )
    

#     print('8. openai reply, add to zep')
#     llm_reply = response.choices[0].message.content
#     await zep.memory.add(
#         session_id=context.user_data['session_id'],
#         messages=[Message(role_type="assistant", role=bot_name, content=llm_reply)],
#     )
#     last_bot_message=llm_reply
#     print('9. send reply to telegram')
#     await update.message.reply_text(llm_reply)


# def send_action(action):
#     """Sends `action` while processing func command."""


#     def decorator(func):
#         @wraps(func)
#         async def command_func(update, context, *args, **kwargs):
#             context.user_data['isLoading'] = True
#             # await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action=action)
#             # hi = await func(update, context,  *args, **kwargs)
#             # print(hi)
#             # return hi
#             async def loopUntilDone():
#                 while context.user_data['isLoading'] == True:
#                     print('in loop')
#                     await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action=action)
#                     time.sleep(5)

#             return await asyncio.gather(loopUntilDone(), func(update, context,  *args, **kwargs))
#         return command_func
    
#     return decorator


# @send_action('typing')
async def bot_reply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    # typing = await update.message.reply_text('typing..')
    # print(typing)
    await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action='Typing')
    context.user_data['isLoading'] = True
    # while context.user_data['isLoading']:
    #     if context.user_data['isLoading']:
    #         context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    #         time.sleep(5)
    #     else:
    #         break

    print('3. inquiry sent')
    # if context.user_data['is_loading']:
    #     return
    if not "session_id" in context.user_data:
        context.user_data['session_id'] = generate_session_id(update.effective_user)
    if not "user_id" in context.user_data:
        context.user_data['user_id'] = check_username_or_id(update.effective_user)
    if not "last_bot_message" in context.user_data:
        context.user_data['last_bot_message'] = ""

        # need to force user when user session ended
        try:
            await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action='Typing')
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

    print('4. add inquiry to zep')
    await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action='Typing')
    await zep.memory.add(
        session_id=context.user_data['session_id'],
        messages=[Message(role_type="user", role=context.user_data['user_name'], content=update.message.text)],
    )

    await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action='Typing')
    memory = await zep.memory.get(session_id=context.user_data['session_id'])

    print('5. get memory from zep')
    message_text=update.message.text.lower()
    # if any(q in message_text for q in ["show me"]):
    #     # override chat manually
    # else:
        # await send_reply(update,memory, context)
    # await send_reply(update,memory, context)

    # await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        

    print('6. compile message for openai')
    messages = [
            {"role": "system", "content": get_file(rules_file, 'text')},
            {"role": "system", "content": str(get_file(fact_file, 'json'))},
            {"role": "assistant", "content": context.user_data['last_bot_message']},
            {"role": "system", "content": memory.context},
            {"role": "user", "content": update.message.text},
        ]

    print('7. hit openai')
    await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action='Typing')
    response = client.chat.completions.create(
            model=model,
            messages=messages,
            # tools=tools,
        )

    print('8. openai reply, add to zep')
    llm_reply = response.choices[0].message.content
    try:
        await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action='Typing')
        await zep.memory.add(
            session_id=context.user_data['session_id'],
            messages=[Message(role_type="assistant", role=bot_name, content=llm_reply[:2499])],
        )
    except Exception as e:
        print(e)
    context.user_data['last_bot_message']=llm_reply
    # context.user_data['isLoading'] = False
    print('9. send reply to telegram')
    # await update.message.delete(message_id = typing.message_id, chat_id = update.effective_message.chat_id)
    await update.message.reply_text(llm_reply)
    return 'done'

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
    app = Application.builder().token(bot_token).concurrent_updates(True).read_timeout(120).write_timeout(120).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("restart", delete_user))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot_reply))

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()