from tweepy.streaming import StreamListener
from tweepy import OAuthHandler
from tweepy import Stream

consumer_key = 'jEi24sXRKlntEnhqwKrQHx1fB'
consumer_secret = 'GR0119ayIHfU1jG5EliVCGMgEOwoJesL7dNb7bKpJtxX0gIohS'
access_token = '1523938265157763072-EPPwieWeTm8hAocZjjmfVUoBuUM2pz'
access_secret = '8jOrmiqOGGj5L83qJaOdEWbCpIA44EApsKWPIsw5Y2hVr'

class StdOutListener(StreamListener):
    def on_data(self, data):
        try:
            with open('data/tweetdata.txt', 'a') as tf:
                tf.write(data)
            print(data)
            return True
        except Exception as e:
            print("Error writing to file:", str(e))
            return False

    def on_error(self, status):
        print("Error:", status)
        return False

if __name__ == '__main__':
    l = StdOutListener()
    auth = OAuthHandler(consumer_key, consumer_secret)
    auth.set_access_token(access_token, access_secret)
    stream = Stream(auth, l)

    # Track relevant keywords
    keywords = ['depression', 'anxiety', 'mental health', 'suicide', 'stress', 'sad']
    stream.filter(track=keywords)
