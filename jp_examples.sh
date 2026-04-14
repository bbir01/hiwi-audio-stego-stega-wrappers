#!/bin/sh
clear
SEPARATOR="##################################################"

# set filter parameters
SAMPLERATE="44100"
FORMAT="ogg"
METHOD="PrimeFactorInterpolatedMethod"
JSON_LOG="io/example_output/log.json"

# filter for recoverable (e.g. how many embeds are theoretically possible)
#Q0="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable==\`true\`]"
#Q1="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable==\`false\`]"
#Q2="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable==\`null\`]"

# filter for recoverable2 (e.g. for how many embeds it was possible to extract the message back from the written file)
Q0="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable2==\`true\`]"
Q1="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable2==\`false\`]"
Q2="table[?samplerate==\`${SAMPLERATE}\` && format=='${FORMAT}' && method=='${METHOD}' && recoverable2==\`null\`]"

# for more advanced queries see https://jmespath.org/examples.html https://jmespath.org/specification.html

# apply jmespath queries to json log
R0LEN=$(./jp -f $JSON_LOG "length($Q0)")
R1LEN=$(./jp -f $JSON_LOG "length($Q1)")
R2LEN=$(./jp -f $JSON_LOG "length($Q2)")

# print results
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
echo "$SAMPLERATE-$FORMAT-$METHOD $R0LEN:$R1LEN:$R2LEN"
echo $SEPARATOR
