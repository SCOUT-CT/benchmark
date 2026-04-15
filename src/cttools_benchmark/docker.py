import logging

import docker
from tqdm import tqdm

from .common_config import CommonConfig, EnvConfig

logger = logging.getLogger(CommonConfig().logging.LOGGER_NAME)


def build_image(path: str, tag: str, dockerfile: str) -> str:
    client = docker.APIClient(base_url="unix://var/run/docker.sock")
    existing = client.images(tag)
    if len(existing) == 1:
        logger.info(f"Found existing image ({existing[0]['Id']})")
        return _parse_img_id(existing[0]["Id"])
    logger.debug(client.images(tag))
    output = client.build(
        path=path, rm=True, tag=tag, quiet=False, decode=True, dockerfile=dockerfile, buildargs={'UID': str(EnvConfig().app_uid)}
    )
    id = None
    for chunk in tqdm(output, desc=f"Building docker image {tag}"):
        if "aux" in chunk:
            id = chunk["aux"]["ID"]
        elif "error" in chunk:
            logger.error(f"Build error: {chunk['error']}")
            raise Exception("Docker image build error.")
    if id is None:
        raise Exception("Docker image build : Cannot retrieve the image ID.")
    logger.info(f"Built image with id {id}")
    return _parse_img_id(id)


def _parse_img_id(id: str) -> str:
    return id.split(":")[1]
