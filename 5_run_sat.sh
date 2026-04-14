#!/bin/bash

docker run --rm --volume $(pwd)/io:/opt/io sts-sat $@
exit $?
