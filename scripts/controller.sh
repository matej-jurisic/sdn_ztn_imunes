#!/bin/sh
echo "nameserver 8.8.8.8" > /etc/resolv.conf
apt-get update
apt-get install libssl-dev libffi-dev zlib1g-dev
apt-get install build-essential
apt-get install wget
wget https://www.python.org/ftp/python/3.9.18/Python-3.9.18.tgz
tar -xf Python-3.9.18.tgz
cd Python-3.9.18
./configure --enable-optimizations --with-ensurepip=install
make -j$(nproc)
make altinstall
cd ..