import pandas as pd

def calculate_aras(suppliers, criteria, assessments):
    """Menghitung ARAS dan mengembalikan matriks antara serta hasil ranking."""
    if not suppliers or not criteria:
        raise ValueError("Alternatif dan kriteria harus tersedia.")

    total_weight = sum(float(c["bobot"]) for c in criteria)
    if abs(total_weight - 1.0) > 1e-8:
        raise ValueError(f"Total bobot harus 1.00, saat ini {total_weight:.6f}.")

    raw = []
    for supplier in suppliers:
        row = []
        for criterion in criteria:
            key = (supplier["id"], criterion["id"])
            if key not in assessments:
                raise ValueError(f"Nilai {supplier['nama_supplier']} untuk {criterion['nama_kriteria']} belum diisi.")
            value = float(assessments[key])
            if value <= 0:
                raise ValueError("Semua nilai harus lebih besar dari nol.")
            row.append(value)
        raw.append(row)

    # A0: nilai terbaik pada setiap kriteria.
    a0 = []
    for j, criterion in enumerate(criteria):
        col = [row[j] for row in raw]
        attribute = criterion["atribut"].lower()
        if attribute == "benefit":
            a0.append(max(col))
        elif attribute == "cost":
            a0.append(min(col))
        else:
            raise ValueError("Atribut kriteria harus Benefit atau Cost.")

    # Tambahkan A0 ke matriks keputusan.
    matrix = [a0] + raw
    labels = ["A0 (Optimal)"] + [s["kode_supplier"] for s in suppliers]

    # Cost: transformasi reciprocal sebelum normalisasi.
    transformed = []
    for row in matrix:
        current = []
        for j, criterion in enumerate(criteria):
            value = float(row[j])
            if criterion["atribut"].lower() == "cost":
                value = 1.0 / value
            current.append(value)
        transformed.append(current)

    denominators = [
        sum(transformed[i][j] for i in range(len(transformed)))
        for j in range(len(criteria))
    ]
    normalized = [
        [transformed[i][j] / denominators[j] for j in range(len(criteria))]
        for i in range(len(transformed))
    ]

    weights = [float(c["bobot"]) for c in criteria]
    weighted = [
        [normalized[i][j] * weights[j] for j in range(len(criteria))]
        for i in range(len(normalized))
    ]

    s_values = [sum(row) for row in weighted]
    s0 = s_values[0]
    if s0 <= 0:
        raise ValueError("Nilai S0 tidak valid.")
    k_values = [s / s0 for s in s_values]

    results = []
    for idx, supplier in enumerate(suppliers, start=1):
        results.append({
            "supplier_id": supplier["id"],
            "kode_supplier": supplier["kode_supplier"],
            "nama_supplier": supplier["nama_supplier"],
            "nilai_si": s_values[idx],
            "nilai_ki": k_values[idx],
        })
    results.sort(key=lambda x: x["nilai_ki"], reverse=True)
    for rank, result in enumerate(results, start=1):
        result["ranking"] = rank

    columns = [c["kode_kriteria"] for c in criteria]
    normalized_df = pd.DataFrame(normalized, columns=columns)
    normalized_df.insert(0, "Alternatif", labels)
    weighted_df = pd.DataFrame(weighted, columns=columns)
    weighted_df.insert(0, "Alternatif", labels)

    return {
        "a0": a0,
        "normalized_matrix": normalized_df,
        "weighted_matrix": weighted_df,
        "s_values": s_values,
        "k_values": k_values,
        "s0": s0,
        "results": results,
    }
