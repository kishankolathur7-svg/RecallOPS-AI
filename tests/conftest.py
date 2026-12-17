import os


# Use isolated test configuration.
# Never connect unit tests to production services.

os.environ.update({
    # Test database configuration
    "HOST": "127.0.0.1",
    "PORT": "1",
    "DATABASE": "recallops_test",
    "USER": "test_user",
    "PASSWORD": "test_password",

    # Test Hindsight configuration
    "HINDSIGHT_API_URL": "http://127.0.0.1:1",
    "HINDSIGHT_API_KEY": "test-hindsight-key",
    "HINDSIGHT_BANK_ID": "recallops-test",

    # Test Groq configuration
    "GROQ_API_KEY": "test-groq-key",
    "GROQ_MODEL": "test-model",

    # Test security configuration
    "SECRET_KEY": "test-secret-key",
    "FEEDBACK_VERIFICATION_TOKEN": "test-verification-token",
    "FLASK_DEBUG": "False"
})