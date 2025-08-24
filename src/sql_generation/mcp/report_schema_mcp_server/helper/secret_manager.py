import boto3
import json
import logging

def get_secret(secret_name, region_name="eu-west-1"):
    """
    Retrieve a secret from AWS Secrets Manager.

    :param secret_name: Name of the secret in AWS Secrets Manager.
    :param region_name: AWS region where the secret is stored.
    :return: Dictionary containing secret values.
    """
    logging.info(f"Fetching secret: {secret_name} from region: {region_name}")
    
    session = boto3.session.Session()
    client = session.client(
        service_name="secretsmanager",
        region_name=region_name
    )

    try:
        response = client.get_secret_value(SecretId=secret_name)

        if 'SecretString' in response:
            secret_dict = json.loads(response['SecretString'])
            logging.info(f"Successfully retrieved secret: {secret_name}")
            return secret_dict
        else:
            raise Exception("SecretBinary format is not supported.")
    except Exception as e:
        logging.error(f"Error fetching secret: {e}")
        raise
