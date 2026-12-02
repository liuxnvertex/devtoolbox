SHELL := /bin/bash

wsl:
	wsl -d Ubuntu-20.04

codex:
	export HTTP_PROXY=http://10.168.0.114:7890;\
	export HTTPS_PROXY=http://10.168.0.114:7890;\
	codex

agy:
	export HTTP_PROXY=http://10.168.0.114:7890;\
	export HTTPS_PROXY=http://10.168.0.114:7890;\
	agy