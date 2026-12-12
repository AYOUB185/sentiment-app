# Sentiment application

The application analyzes French customer reviews and returns one of three labels:
POSITIVE, NEGATIVE, or INDETERMINE. The INDETERMINE label asks a human to review
the result when the classifier is not confident enough.

The sentiment API exposes GET /health to report whether the classifier is loaded
and POST /predict to classify one review. The prediction request uses a JSON
object with a text field.

The Streamlit user interface communicates with the API through HTTP. It does
not load the sentiment model directly.
