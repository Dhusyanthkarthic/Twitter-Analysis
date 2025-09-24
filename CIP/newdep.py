

import json
import pandas as pd
import time
import numpy as np
import itertools
import matplotlib.pyplot as plt 
from sklearn.metrics import confusion_matrix
from sklearn.feature_extraction.text import CountVectorizer
from sklearn import metrics
from nltk.tokenize import word_tokenize
import nltk
from sklearn.tree import DecisionTreeClassifier
import gradio as gr

nltk.download('punkt')

tweets_data = []
x = []
y = []

# New list to store reason labels
reason_labels = []

vectorizer = CountVectorizer(stop_words='english')

def retrieveTweet(data_url):
    tweets_data_path = data_url
    tweets_file = open(tweets_data_path, "r")
    for line in tweets_file:
        try:
            tweet = json.loads(line)
            tweets_data.append(tweet)
        except:
            continue

def retrieveProcessedData(Pdata_url):
    sent = pd.read_excel(Pdata_url)
    for i in range(len(tweets_data)):
        if tweets_data[i]['id']==sent['id'][i]:
            x.append(tweets_data[i]['text'])
            y.append(sent['sentiment'][i])
            reason_labels.append(sent['reason'][i])  # Append reason labels

def plot_confusion_matrix(cm, classes,
                          normalize=False,
                          title='Confusion matrix',
                          cmap=plt.cm.Blues):
    plt.imshow(cm, interpolation='nearest', cmap=cmap)
    plt.title(title)
    plt.colorbar()
    tick_marks = np.arange(len(classes))
    plt.xticks(tick_marks, classes, rotation=45)
    plt.yticks(tick_marks, classes)

    fmt = '.2f' if normalize else 'd'
    thresh = cm.max() / 2.
    for i, j in itertools.product(range(cm.shape[0]), range(cm.shape[1])):
        plt.text(j, i, format(cm[i, j], fmt),
                 horizontalalignment="center",
                 color="white" if cm[i, j] > thresh else "black")

    plt.tight_layout()
    plt.ylabel('True label')
    plt.xlabel('Predicted label')

def multiClassEval(actual, predictions):
    accuracy = metrics.accuracy_score(actual, predictions)
    print("Accuracy: ", accuracy)
    print("Confusion Matrix: ")
    print(confusion_matrix(actual, predictions))

def multiClassClassification(model):
    start_time = time.time()
    train_features = vectorizer.fit_transform(x)

    actual = y
    
    model.fit(train_features, [int(r) for r in y])
    
    test_features = vectorizer.transform(x)
    predictions = model.predict(test_features)
    
    multiClassEval(actual, predictions)
    
    print("Completion Speed", round((time.time() - start_time), 5))
    print()

def findReason(tweet):
    # Split the tweet into words
    words = word_tokenize(tweet.lower())
    reasons = []
    # Check for keywords indicating negative sentiment reasons
    for word in words:
        if word in ['anxiety', 'anxious', 'anxiously']:
            reasons.append('anxiety')
        elif word in ['sleepless', 'not slept', 'havent slept']:
            reasons.append('sleepless')
        elif word in ['worthless','not good']:
            reasons.append('worthless')
        elif word in ['hopeless','feeling alone','alone']:
            reasons.append('hopeless')
        elif word in ['stressful', 'stressed']:
            reasons.append('stressful')
        elif word in ['worried', 'worries', 'worrying']:
            reasons.append('worry')
        elif word in ['depressed', 'depressing', 'depression']:
            reasons.append('depression')
    return reasons

def runall():     
    retrieveTweet('data/tweetdata.txt')  
    retrieveProcessedData('processed_data/output.xlsx')

    # Multinomial Naive Bayes
    from sklearn.naive_bayes import MultinomialNB
    nb = MultinomialNB()
    print("Naive Bayes Classifier:")
    multiClassClassification(nb)

    # Decision Tree
    from sklearn.tree import DecisionTreeClassifier
    dtree = DecisionTreeClassifier()
    print("Decision Tree Classifier:")
    multiClassClassification(dtree)

    # Support Vector Machine
    from sklearn.svm import SVC
    svc = SVC()
    print("Support Vector Machine Classifier:")
    multiClassClassification(svc)

    # K Nearest Neighbors
    from sklearn.neighbors import KNeighborsClassifier
    knn = KNeighborsClassifier()
    print("K Nearest Neighbors Classifier:")
    multiClassClassification(knn)

    # Random Forest
    from sklearn.ensemble import RandomForestClassifier
    rf = RandomForestClassifier()
    print("Random Forest Classifier:")
    multiClassClassification(rf)

runall()

def classifyInputTweet(inputtweet):
    train_features = vectorizer.fit_transform(x)
    model = DecisionTreeClassifier()  # You can use any model trained earlier
    model.fit(train_features, [int(r) for r in y])
    input_tweet_features = vectorizer.transform([inputtweet])
    prediction = model.predict(input_tweet_features)

    if prediction == -1:
        # Negative sentiment detected, now find reasons
        reasons = findReason(inputtweet)
        if len(reasons) > 0:
            reason_str = ', '.join(reasons)
        else:
            reason_str = "Reasons not found."
        return f"Negative sentiment. Reasons: {reason_str}"
    elif prediction == 0:
        return "Neutral sentiment"
    elif prediction == 1:
        return "Positive sentiment"
    else:
        return "Unknown"

iface = gr.Interface(fn=classifyInputTweet, inputs="text", outputs="text", title="Sentiment Analysis")
iface.launch()
