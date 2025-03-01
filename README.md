# andriantam-bot

## a digital twin of andriantam

WIP

## Set up Environment

Set .env variables, fill in accordingly.

```
cp .env.example .env
```

### Dont have a Telegram bot API Key?

1. Go to `https://web.telegram.org/`, and sign in. This will be easier on desktop.
2. Search for `botfather`
3. Click start
4. Input `/newbot`, fill in the name and username. It is highly recommended to add the word `bot` in it.
5. You Telegram API key will be generated.

### Dont have a Novita API key?

1. Go to `https://novita.ai/`
2. Log in or create an account.
3. Click on the profile icon > settings > key management
4. Add new key, key name can be like `<your-name>-bot`.
5. Your Novita API key will be generated.

### Large Language Model (LLM) key

1. You need an LLM as your chat model, there are many choices so choose any from `https://novita.ai/models/llm/`
2. Select an LLM on the dropdown, then click `API` > `Python`. you will see the `base_url` and `model` there, add it to your `.env`

### New to Zep AI

Zep is a Long term memory system to store chats in a "long term memory" using graph nodes.

1. Sign up / log in at `https://app.getzep.com/`
2. Create a project, it will prompt for a key name and use the same like `<your-name>-bot`.
3. Your Zep Key will be generated.

## Installation

```
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
<!-- pip3 install zep-cloud openai rich python-dotenv -->
```

## Create your own rules and context

```
cp facts.txt.example facts.txt
cp rules.txt.example rules.txt
```

edit the 2 files according to your liking

## Start the bot

```

python main.py

```

```

```

## Deploy to Heroku

```
heroku ps:scale worker=1

// bring down pod
heroku ps:scale worker=0
```
