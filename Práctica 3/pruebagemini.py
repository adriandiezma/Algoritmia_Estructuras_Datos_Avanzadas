from p3 import (
    needleman_wunsch_matrix,
    needleman_wunsch_backtracking,
    smith_waterman_matrix,
    smith_waterman_backtracking,
)

# 1. Anexo NW
m_nw = needleman_wunsch_matrix("HEAL", "HIEL")
assert needleman_wunsch_backtracking(m_nw, "HEAL", "HIEL") == ("H-EAL", "HIE-L", 4)

# 2. Anexo SW
m_sw = smith_waterman_matrix("PAWHEAE", "HEAL")
assert smith_waterman_backtracking(m_sw, "PAWHEAE", "HEAL") == ("HEA", "HEA", 6)

# 3. Cadenas vacías
assert needleman_wunsch_backtracking(needleman_wunsch_matrix("", ""), "", "") == ("", "", 0)
assert needleman_wunsch_backtracking(needleman_wunsch_matrix("ABC", ""), "ABC", "") == ("ABC", "---", -3)
assert needleman_wunsch_backtracking(needleman_wunsch_matrix("", "AB"), "", "AB") == ("--", "AB", -2)
assert smith_waterman_backtracking(smith_waterman_matrix("ABC", ""), "ABC", "") == ("", "", 0)

# 4. Sin coincidencias & Case-sensitive
assert smith_waterman_backtracking(smith_waterman_matrix("heal", "HEAL"), "heal", "HEAL") == ("", "", 0)

# 5. Primer máximo en SW (seq2 en filas -> "GT" aparece en filas superiores a "AC")
m_tie = smith_waterman_matrix("AC_GT", "GT_AC")
assert smith_waterman_backtracking(m_tie, "AC_GT", "GT_AC") == ("GT", "GT", 4)

# 6. Parámetros personalizados
m_custom = needleman_wunsch_matrix("AG", "AT", match=5, mismatch=-3, gap=-2)
assert needleman_wunsch_backtracking(m_custom, "AG", "AT", match=5, mismatch=-3, gap=-2) == ("AG", "AT", 2)

print("Todos los tests del Apartado I pasaron correctamente.")