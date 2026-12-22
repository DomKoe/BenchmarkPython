'''
OWASP Benchmark for Python v0.1

This file is part of the Open Web Application Security Project (OWASP) Benchmark Project.
For details, please see https://owasp.org/www-project-benchmark.

The OWASP Benchmark is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License as published by the Free Software Foundation, version 3.

The OWASP Benchmark is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
PURPOSE. See the GNU General Public License for more details.

  Created: 2026

The user collection of the NoSQL injection cases, kept in memory by mongomock.
'''


def users():
    """A fresh collection, so that no case sees what another did."""
    import mongomock

    collection = mongomock.MongoClient().benchmark.users
    collection.insert_many([{'username': 'User01', 'password': 'P455w0rd'},
                            {'username': 'User02', 'password': 'B3nchM3rk'}])
    return collection
