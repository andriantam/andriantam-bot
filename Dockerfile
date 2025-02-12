FROM python:3.13
# Or any preferred Python version.
ADD bot.py .
# RUN pip install -r requirements.txt

COPY requirements.txt /tmp/
COPY facts.txt /tmp/
COPY rules.txt /tmp/
RUN pip3 install --requirement /tmp/requirements.txt
COPY . /tmp/

CMD python bot.py

# Or enter the name of your unique directory and parameter set.
