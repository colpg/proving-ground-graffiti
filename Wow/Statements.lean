import Wow.C40
import Wow.C133
import Wow.C189
import Wow.C199

/-!
# One named statement per problem

Each is the type of a theorem that Formal Conjectures states and tags as open, taken by name, at the
lowest universe: the vertices of the graph are a type in `Type`. Written by tools/import_wow.py.
-/

abbrev WowGoal.c40.Statement : Prop := type_of% @WrittenOnTheWallII.GraphConjecture40.conjecture40.{0}

abbrev WowGoal.c133.Statement : Prop := type_of% @WrittenOnTheWallII.GraphConjecture133.conjecture133.{0}

abbrev WowGoal.c189.Statement : Prop := type_of% @WrittenOnTheWallII.GraphConjecture189.conjecture189.{0}

abbrev WowGoal.c199.Statement : Prop := type_of% @WrittenOnTheWallII.GraphConjecture199.conjecture199.{0}
