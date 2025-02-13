FROM python:3.13
# Or any preferred Python version.
ADD bot.py .
# RUN pip install -r requirements.txt

COPY requirements.txt /tmp/
COPY facts.txt /tmp/
COPY rules.txt /tmp/
COPY facts.json /tmp/

ENV ZEP_API_KEY='z_1dWlkIjoiMWU2ZGYwYzEtMjQxYy00ZTYyLTg0NmItZmNmYzViZjBkNzgxIn0.PnCNc7kdOocPCZYQAJ2L7TxhH4DnYy_pfvCRZ--5sb0ZEQGXr3Et32Q8ZEA60dnOocwCuUhdSO-CKAgNZzOBrw'
ENV BOT_TOKEN='7585415986:AAEup94550fdGXtt29r_3Jki1rTubxzS6QU'
ENV NOVITA_API_KEY='sk_IqRgQOAD8Dsk7humpFQ-UiltsJ9b2ZM3VVblKUgbyC8'
ENV BASE_URL='https://api.novita.ai/v3/openai'
ENV MODEL='deepseek/deepseek_v3'
ENV BOT_NAME='andriantam-bot'
RUN pip3 install --requirement /tmp/requirements.txt
COPY . /tmp/

CMD python bot.py

# Or enter the name of your unique directory and parameter set.
