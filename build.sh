#!/bin/bash

docker build --tag sts-taf taf-wrapper/ && docker build --tag sts-sat sat-wrapper/
exit $?
