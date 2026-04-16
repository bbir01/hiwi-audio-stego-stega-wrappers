#!/bin/sh
clear
SEPARATOR="##################################################"

# set filter parameters
SAMPLERATE="44100"
FORMAT="ogg"
METHOD="PrimeFactorInterpolatedMethod"
JSON_LOG="io/example_output/taf/log.json"

# filter for recoverable2 (for how many embeds it was possible to extract the message back from the written file)
Q0="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable2==\`true\`]" # embeddings are recoverable from stego file
Q1="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable2==\`false\`]" # not recoverable; wrong message
Q2="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable2==\`null\`]" # not recoverable; error

# those query translate roughly to 'SELECT * FROM json WHERE samplerate=x AND format=y AND method=z AND recoverable2=l'

# for more advanced queries see https://jmespath.org/examples.html https://jmespath.org/specification.html

# apply jmespath queries to json log (count results for each query)
R0LEN=$(./jp -f $JSON_LOG "length($Q0)")
R1LEN=$(./jp -f $JSON_LOG "length($Q1)")
R2LEN=$(./jp -f $JSON_LOG "length($Q2)")

# print results
echo "SAMPLERATE-FORMAT-METHOD l1:l2:l3"
echo "$SAMPLERATE-$FORMAT-$METHOD $R0LEN:$R1LEN:$R2LEN"

echo $SEPARATOR
echo "(${R0LEN}x) $Q0"
echo $SEPARATOR
./jp -f $JSON_LOG "$Q0"

echo $SEPARATOR
echo "(${R1LEN}x) $Q1"
echo $SEPARATOR
./jp -f $JSON_LOG "$Q1"

echo $SEPARATOR
echo "(${R2LEN}x) $Q2"
echo $SEPARATOR
./jp -f $JSON_LOG "$Q2"

echo $SEPARATOR
echo "SAMPLERATE-FORMAT-METHOD l1:l2:l3"
echo "$SAMPLERATE-$FORMAT-$METHOD $R0LEN:$R1LEN:$R2LEN"
echo $SEPARATOR
