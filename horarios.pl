horario_valido(Disponibilidades, Minimo, Bloque, Asistentes) :-
    between(1, 13, Bloque),
    findall(Alumno, member([Alumno, Bloque], Disponibilidades), Asistentes),
    length(Asistentes, Cantidad),
    Cantidad >= Minimo.

mostrar_resultados(Disponibilidades, Minimo) :-
    findall([Bloque, Asistentes],
            horario_valido(Disponibilidades, Minimo, Bloque, Asistentes),
            Resultados),
    writeln(Resultados).