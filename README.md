# Tiny Checkers Engine

A checkers engine (8x8 English draughts, OpenSpiel rules) in at most
4,096 bytes of Python: bitboard-free negamax with alpha-beta, a
transposition table, killer/history move ordering, capture quiescence,
a fixed node budget (deterministic), and a material + piece-square
evaluation with a trade bonus.

`main.py` is the whole engine. It talks to the make.fun env over HTTP
(`MAKEFUN_ENV_URL`): `POST /game` serves the game, `POST /move`
plays a move. Python 3.13, standard library only.

Entry for "The strongest checkers engine in 4 KB of Python" on
make.fun.
