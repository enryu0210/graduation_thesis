# X1 재생 서버: SR-BH 논문이 밝힌 구성(Apache + ModSecurity 2.9.2 + CRS 3.3.0, 탐지 전용)을 맞춘다.
# 18.04 를 고른 이유는 패키지 저장소의 ModSecurity 가 정확히 2.9.2 이기 때문이다.
FROM ubuntu:18.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-security2 python3 curl ca-certificates && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /tmp/crs.tgz https://codeload.github.com/coreruleset/coreruleset/tar.gz/refs/tags/v3.3.0 \
 && echo "edd6e916aa369890ce689e08cb718afcc66bb95d51a4bea9d3981693d8f0cd98  /tmp/crs.tgz" | sha256sum -c \
 && mkdir /crs && tar xzf /tmp/crs.tgz -C /crs --strip-components=1 && rm /tmp/crs.tgz \
 && cp /crs/crs-setup.conf.example /crs/crs-setup.conf \
 && mkdir -p /var/www/html/blog && echo ok > /var/www/html/blog/index.php \
 && a2enmod headers unique_id security2 && a2dismod -f autoindex && a2dissite 000-default
COPY security2.conf /etc/apache2/mods-available/security2.conf
COPY replay_client.py /replay_client.py
ENTRYPOINT ["python3", "-I", "/replay_client.py"]
