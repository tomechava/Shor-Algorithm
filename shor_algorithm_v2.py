import math
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator
from fractions import Fraction


def circuit_amod15(qc, qr, cr, a):

    if a == 2:
        qc.cswap(qr[4], qr[3], qr[2])
        qc.cswap(qr[4], qr[2], qr[1])
        qc.cswap(qr[4], qr[1], qr[0])
    elif a == 7:
        qc.cswap(qr[4], qr[1], qr[0])
        qc.cswap(qr[4], qr[2], qr[1])
        qc.cswap(qr[4], qr[3], qr[2])
        qc.cx(qr[4], qr[3])
        qc.cx(qr[4], qr[2])
        qc.cx(qr[4], qr[1])
        qc.cx(qr[4], qr[0])
    elif a == 8:
        qc.cswap(qr[4], qr[1], qr[0])
        qc.cswap(qr[4], qr[2], qr[1])
        qc.cswap(qr[4], qr[3], qr[2])
    elif a == 11:
        qc.cswap(qr[4], qr[2], qr[0])
        qc.cswap(qr[4], qr[3], qr[1])
        qc.cx(qr[4], qr[3])
        qc.cx(qr[4], qr[2])
        qc.cx(qr[4], qr[1])
        qc.cx(qr[4], qr[0])
    elif a == 13:
        qc.cswap(qr[4], qr[3], qr[2])
        qc.cswap(qr[4], qr[2], qr[1])
        qc.cswap(qr[4], qr[1], qr[0])
        qc.cx(qr[4], qr[3])
        qc.cx(qr[4], qr[2])
        qc.cx(qr[4], qr[1])
        qc.cx(qr[4], qr[0])


def circuit_aperiod15(qc, qr, cr, a):

    if a == 11:
        circuit_11period15(qc, qr, cr)
        return

    qc.x(qr[0])

    # Apply a^4 mod 15
    qc.h(qr[4])
    qc.h(qr[4])
    qc.measure(qr[4], cr[0])
    qc.reset(qr[4])

    # Apply a^2 mod 15
    qc.h(qr[4])
    qc.cx(qr[4], qr[2])
    qc.cx(qr[4], qr[0])
    with qc.if_test((cr[0], 1)):
        qc.p(math.pi / 2.0, qr[4])
    qc.h(qr[4])
    qc.measure(qr[4], cr[1])
    qc.reset(qr[4])

    # Apply a^1 mod 15
    qc.h(qr[4])
    circuit_amod15(qc, qr, cr, a)
    with qc.if_test((cr, 3)):
        qc.p(3.0 * math.pi / 4.0, qr[4])
    with qc.if_test((cr, 2)):
        qc.p(math.pi / 2.0, qr[4])
    with qc.if_test((cr, 1)):
        qc.p(math.pi / 4.0, qr[4])
    qc.h(qr[4])
    qc.measure(qr[4], cr[2])


def circuit_11period15(qc, qr, cr):

    qc.x(qr[0])

    qc.h(qr[4])
    qc.h(qr[4])
    qc.measure(qr[4], cr[0])
    qc.reset(qr[4])

    qc.h(qr[4])
    with qc.if_test((cr[0], 1)):
        qc.p(math.pi / 2.0, qr[4])
    qc.h(qr[4])
    qc.measure(qr[4], cr[1])
    qc.reset(qr[4])

    qc.h(qr[4])
    qc.cx(qr[4], qr[3])
    qc.cx(qr[4], qr[1])
    with qc.if_test((cr, 3)):
        qc.p(3.0 * math.pi / 4.0, qr[4])
    with qc.if_test((cr, 2)):
        qc.p(math.pi / 2.0, qr[4])
    with qc.if_test((cr, 1)):
        qc.p(math.pi / 4.0, qr[4])
    qc.h(qr[4])
    qc.measure(qr[4], cr[2])


# Crate quantum circuit
q = QuantumRegister(5, "q")
c = ClassicalRegister(5, "c")
shor = QuantumCircuit(q, c)

# Build circuit a=7
circuit_aperiod15(shor, q, c, 7)

# Execute circuit
print("\n" + "="*60)
print("EXECUTING CIRCUIT")
print("="*60)
simulator = AerSimulator()
job = simulator.run(shor, shots=1024)
result = job.result()
counts = result.get_counts(shor)

# Display results
print("\nMEASUREMENT RESULTS (1024 shots):")
print("-" * 60)
for outcome, count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {outcome}: {count:4d} times ({count/1024*100:5.1f}%)")

# Extract period from measurements
print("="*60)
print("EXTRACTING PERIOD FROM MEASUREMENTS")
print("="*60)

# Process each measurement
periods_found = {}
for bitstring, count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
    # Get last 3 bits (measurement qubits)
    measured_value = int(bitstring[-3:], 2)
    
    # Skip if all zeros
    if measured_value == 0:
        phase = 0
        print(f"\nMeasurement: {bitstring} Value: {measured_value}")
        print(f"  Phase: {measured_value}/8 = 0")
        print(f"  Trivial case (s=0)")
        continue
    
    #calculate phase
    phase = measured_value / 8
    
    # Convert to fraction and extract denominator
    frac = Fraction(measured_value, 8).limit_denominator(15)
    r_candidate = frac.denominator
    s = frac.numerator
    
    print(f"\nMeasurement: {bitstring} Value: {measured_value}")
    print(f"  Phase: {measured_value}/8 = {phase} = {frac.numerator}/{frac.denominator}")
    print(f"  s={s}, r={r_candidate} (s/r = {s}/{r_candidate})")
    
    if r_candidate not in periods_found:
        periods_found[r_candidate] = 0
    periods_found[r_candidate] += count

# sumary
print("\n" + "-"*60)
print("PERIOD CANDIDATES SUMARY:")
print("-"*60)
for r, total_counts in sorted(periods_found.items()):
    print(f"  r = {r}: in {total_counts} measurements")

# most likely period
if periods_found:
    most_likely_r = max(periods_found, key=periods_found.get)
    print(f"\nMost likely period: r = {most_likely_r}")
else:
    print("\nNo valid period candidates found.")    
    print("="*60 + "\n")