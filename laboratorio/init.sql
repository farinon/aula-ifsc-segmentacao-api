-- Dados e credenciais exclusivamente fictícios para o laboratório local.
CREATE ROLE aplicativo LOGIN PASSWORD 'apenas-laboratorio';
CREATE TABLE reservas (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    hospede text NOT NULL,
    quarto text NOT NULL
);
INSERT INTO reservas (hospede, quarto) VALUES
    ('Ana - pessoa ficticia', '101'),
    ('Bruno - pessoa ficticia', '202');
GRANT CONNECT ON DATABASE pousada TO aplicativo;
GRANT USAGE ON SCHEMA public TO aplicativo;
GRANT SELECT ON reservas TO aplicativo;
