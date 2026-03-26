import boto3
from Settings.config import settings


class cloudflare:
    def __init__(self):
        self.s3 = boto3.client(
            service_name="s3",
            endpoint_url=settings.endpoint_cloudflare,
            aws_access_key_id=settings.aws_access_key,
            aws_secret_access_key=settings.aws_secret_key,
        )

    def upload(self, user_id, file, filename):
        try:
            with open(file, "rb") as f:
                self.s3.upload_fileobj(
                    f, settings.bucket_name, f"{user_id}/Maps/{filename}"
                )
            return True
        except Exception as e:
            print(e)
            return False

    def delete(self, user_id, filename):
        try:
            self.s3.delete_object(
                Bucket=settings.bucket_name, Key=f"{user_id}/Maps/{filename}"
            )
            return True
        except Exception as e:
            print(e)
            return False
