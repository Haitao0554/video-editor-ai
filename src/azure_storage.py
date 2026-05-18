import os
from azure.storage.blob import BlobServiceClient, ContentSettings
from src.config import (
    AZURE_STORAGE_CONNECTION_STRING,
    AZURE_STORAGE_CONTAINER_INPUT,
    AZURE_STORAGE_CONTAINER_OUTPUT,
)


class AzureStorageClient:
    """Azure Blob Storage 操作封装"""

    def __init__(self):
        if not AZURE_STORAGE_CONNECTION_STRING:
            raise ValueError("AZURE_STORAGE_CONNECTION_STRING 未配置")
        self.client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)

    def _ensure_container(self, container_name: str):
        container_client = self.client.get_container_client(container_name)
        if not container_client.exists():
            container_client.create_container()

    def upload_video(self, local_path: str, blob_name: str = None, container: str = None) -> str:
        """
        上传视频到 Azure Blob Storage

        :param local_path: 本地文件路径
        :param blob_name: Blob 名称（默认用文件名）
        :param container: 容器名称（默认用 input 容器）
        :return: Blob URL
        """
        container = container or AZURE_STORAGE_CONTAINER_INPUT
        blob_name = blob_name or os.path.basename(local_path)
        self._ensure_container(container)

        blob_client = self.client.get_blob_client(container=container, blob=blob_name)
        content_settings = ContentSettings(content_type="video/mp4")

        with open(local_path, "rb") as f:
            blob_client.upload_blob(f, overwrite=True, content_settings=content_settings)

        return blob_client.url

    def download_video(self, blob_name: str, local_path: str, container: str = None) -> str:
        """
        从 Azure Blob Storage 下载视频

        :param blob_name: Blob 名称
        :param local_path: 本地保存路径
        :param container: 容器名称（默认用 input 容器）
        :return: 本地文件路径
        """
        container = container or AZURE_STORAGE_CONTAINER_INPUT
        os.makedirs(os.path.dirname(local_path), exist_ok=True)

        blob_client = self.client.get_blob_client(container=container, blob=blob_name)
        with open(local_path, "wb") as f:
            f.write(blob_client.download_blob().readall())

        return local_path

    def list_videos(self, container: str = None) -> list[str]:
        """列出容器中的所有视频文件"""
        container = container or AZURE_STORAGE_CONTAINER_INPUT
        self._ensure_container(container)
        container_client = self.client.get_container_client(container)
        return [blob.name for blob in container_client.list_blobs()]

    def upload_output(self, local_path: str, blob_name: str = None) -> str:
        """上传剪辑结果到 output 容器"""
        return self.upload_video(
            local_path,
            blob_name=blob_name,
            container=AZURE_STORAGE_CONTAINER_OUTPUT,
        )
