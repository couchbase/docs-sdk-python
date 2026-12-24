from couchbase.durability import (Durability,
                                  ServerDurability,
                                  ClientDurability,
                                  ReplicateTo,
                                  PersistTo)
from couchbase.exceptions import (CASMismatchException,
                                  CouchbaseException,
                                  DocumentExistsException,
                                  DocumentUnretrievableException,
                                  PathExistsException,
                                  PathNotFoundException,
                                  SubdocCantInsertValueException,
                                  SubdocPathMismatchException)
from couchbase.cluster import Cluster
from couchbase.auth import PasswordAuthenticator
import couchbase.subdocument as SD
from couchbase.options import ClusterOptions, MutateInOptions

cluster = Cluster.connect('couchbase://your-ip',
                  ClusterOptions(PasswordAuthenticator('Administrator',
                                                       'password')))
bucket = cluster.bucket('travel-sample')
collection = bucket.default_collection()

json_doc = {
    'title': 'Ayr (Scotland)',
    'name': 'Enterkine House Hotel',
    'address': 'by Annbank. Ayrshire',
    'directions': '5 miles off A77, follow B742 to Mossblown then Annbank',
    'phone': '+44 1292 520580',
    'tollfree': None,
    'email': None,
    'fax': None,
    'url': 'http://www.enterkine.com',
    'checkin': '2.00pm',
    'checkout': '11am',
    'price': 'from £100',
    'geo': {
        'lat': 55.48034590743372,
        'lon': -4.51612114906311,
        'accuracy': 'ROOFTOP',
    },
    'type': 'hotel',
    'id': 1368,
    'country': 'United Kingdom',
    'city': 'South Ayrshire',
    'state': None,
    'reviews': [],
    'public_likes': [
        'Georgette Rutherford V',
        'Ms. Devante Bruen',
        'Anderson Schmidt',
        'Mr. Kareem Harvey',
        'Tessie Shields',
        'Floyd Bradtke III',
        'Maurice McDermott',
        'Michel Franecki',
        'Laila Ernser',
    ],
    'vacancy': True,
    'description': 'four star country house hotel situated in 350 acres of woodland estate yet only 10 mins from Prestwick ,Ayr and Troon. Award winning food by Paul Moffat and team',
    'alias': None,
    'pets_ok': False,
    'free_breakfast': True,
    'free_internet': False,
    'free_parking': False,
}

try:
    collection.insert('hotel_1368', json_doc)
except DocumentExistsException:
    collection.remove('hotel_1368')
    collection.insert('hotel_1368', json_doc)

# tag::lookup_in[]
result = collection.lookup_in('hotel_1368',
                              [SD.get('country')])
country = result.content_as[str](0)  # 'United Kingdom'
# end::lookup_in[]
print(country)

# fixed in v. 3.1.0; prior to 3.1. result.exists(index)
#   would throw an exception if the path did not exist
# tag::lookup_in_exists[]
result = collection.lookup_in('hotel_1368', [SD.exists('geo.does_not_exist')])
print(f'Path exists: {result.exists(0)}.')
# Path exists:  False.
# end::lookup_in_exists[]

# NOTE:  result.content_as[bool](1) would return False
#        this is b/c when checking if a path exists
#        no content is returned and None evaluates to False

try:
    print('Path exists {}.'.format(result.content_as[bool](0)))
except PathNotFoundException:
    print('Path does not exist')

# tag::lookup_in_multi[]
result = collection.lookup_in('hotel_1368',[SD.get('country'),
                                            SD.exists('public_likes[-1]')])

print('{0}'.format(result.content_as[str](0)))
print('Path exists: {}.'.format(result.exists(1)))
# path exists: True.
# end::lookup_in_multi[]

# tag::mutate_in_upsert[]
collection.mutate_in('hotel_1368', [SD.upsert('fax', '311-555-0151')])
# end::mutate_in_upsert[]

# tag::mutate_in_insert[]
collection.mutate_in('hotel_1368', [SD.insert('alt_email', 'hotel1368-alt@example.com')])

try:
    collection.mutate_in('hotel_1368', [SD.insert('email', 'hotel1368@example.com')])
except PathExistsException:
    print('Path exists, cannot use insert.')
# end::mutate_in_insert[]

# tag::combine_dict[]
collection.mutate_in('hotel_1368',(SD.remove('fax'),
                                   SD.replace('email','hotel1368@example.com')))
# end::combine_dict[]

# NOTE:  the mutate_in() operation expects a tuple or list
# tag::array_append[]
collection.mutate_in('hotel_1368', (SD.array_append('public_likes', 'Mike Rutherford'),))

# public_likes is now ['Georgette Rutherford V', ..., 'Laila Ernser', 'Mike Rutherford']
# end::array_append[]

# tag::array_prepend[]
collection.mutate_in('hotel_1368', [SD.array_prepend('public_likes', 'John Smith')])

# public_likes is now ['John Smith', 'Georgette Rutherford V', ...]
# end::array_prepend[]

# tag::create_array[]
collection.upsert('my_array', [])
collection.mutate_in('my_array', [SD.array_append('', 'some element')])

# the document my_array is now ['some element']
# end::create_array[]

# tag::add_multi[]
collection.mutate_in('my_array', [SD.array_append('', 'elem1', 'elem2', 'elem3')])

# the document my_array is now ['some_element', 'elem1', 'elem2', 'elem3']
# end::add_multi[]

# tag::add_nested_array[]
collection.mutate_in('my_array', [SD.array_append('', ['elem4', 'elem5', 'elem6'])])

# the document my_array is now ['some_element', 'elem1', 'elem2', 'elem3',
#                                   ['elem4', 'elem5', 'elem6']]]
# end::add_nested_array[]

# tag::add_multi_slow[]
collection.mutate_in('my_array', (SD.array_append('', 'elem7'),
                                  SD.array_append('', 'elem8'),
                                  SD.array_append('', 'elem9')))

# end::add_multi_slow[]

# tag::create_parents_array[]
collection.upsert('some_doc', {})
collection.mutate_in('some_doc', [SD.array_prepend('some.array',
                                                   'Hello',
                                                   'World',
                                                   create_parents=True)])
# end::create_parents_array[]

# tag::array_addunique[]
try:
    collection.mutate_in('hotel_1368', [SD.array_addunique('public_likes', 'Terry Smith')])
    print('Success!')
except PathExistsException:
    print('Path already exists.')

try:
    collection.mutate_in('hotel_1368', [SD.array_addunique('public_likes', 'Terry Smith')])
    print('Success!')
except PathExistsException:
    print('Path already exists.')
# end::array_addunique[]

# cannot add JSON obj w/ array_addunique
try:
    collection.mutate_in('hotel_1368', [SD.array_addunique('public_likes',
                                                           {'new': 'object'})])
except SubdocCantInsertValueException:
    print('Cannot add JSON value w/ array_addunique.')


# cannot add JSON obj w/ array_addunique
collection.mutate_in('hotel_1368', [SD.upsert('reviews',
                                              [{'Date': 'Some date'}])])

try:
    collection.mutate_in('hotel_1368', [SD.array_addunique('reviews', 89)])
except SubdocPathMismatchException:
    print('Cannot use array_addunique if array contains JSON objs.')

# tag::array_insert[]
collection.upsert('array', [])
collection.mutate_in('array', [SD.array_append('', 'hello', 'world')])
collection.mutate_in('array', [SD.array_insert('[1]', 'cruel')])
# end::array_insert[]

# exception raised if attempt to insert in out of bounds position
try:
    collection.mutate_in('array', [SD.array_insert('[6]', '!')])
except PathNotFoundException:
    print('Cannot insert to out of bounds index.')

# can insert into nested arrays as long as the path is appropriate
collection.mutate_in('array', [SD.array_append('', ['another', 'array'])])
collection.mutate_in('array', [SD.array_insert('[3][2]', '!')])

# tag::array_replace[]
collection.mutate_in('hotel_1368', [SD.replace('public_likes[0]', 'Mike Rutherford')])
# end::array_replace[]


# tag::counter1[]
result = collection.mutate_in('hotel_1368', (SD.increment('logins', 1),))
num_logins = collection.get('hotel_1368').content_as[dict]['logins']
print(f'Number of logins: {num_logins}.')
# Number of logins: 1.

# end::counter1[]

# tag::counter2[]
player_key = 'player432'
collection.upsert(player_key, {'gold': 1000})

collection.mutate_in(player_key, (SD.decrement('gold', 150),))
result = collection.lookup_in(player_key, (SD.get('gold'),))
print(f'{player_key} has {result.content_as[int](0)} gold remaining.')
# player432 has 850 gold remaining.
# end::counter2[]

# tag::create_parents[]
collection.mutate_in('hotel_1368', [SD.upsert('level_0.level_1.foo.bar.phone',
                                              dict(
                                                  num='311-555-0101',
                                                  ext=16
                                              ), create_parents=True)])
# end::create_parents[]

# tag::cas1[]
collection.mutate_in('hotel_1368', [SD.array_append('public_likes', 'Ann Smith')])
# end::cas1[]

# tag::cas2[]
collection.mutate_in('hotel_1368', [SD.array_append('reviews', {'author': 'Nedra Cronin',
                                                                'content': 'Very nice hotel'})])
# end::cas2[]

try:
    # tag::cas3[]
    collection.mutate_in('hotel_1368',
                         [SD.array_append('public_likes', 'Nedra Cronin')],
                         MutateInOptions(cas=1234))
    # end::cas3[]
except (DocumentExistsException, CASMismatchException) as ex:
    # we expect an exception here as the CAS value is chosen
    # for example purposes
    print(ex)

try:
    # tag::obs_durability[]
    collection.mutate_in('key',
                         [SD.insert('username', 'jsmith')],
                         MutateInOptions(durability=ClientDurability(ReplicateTo.ONE,
                                                                     PersistTo.ONE)))
    # end::obs_durability[]
except CouchbaseException as ex:
    print('Need to have more than 1 node for durability')
    print(ex)

try:
    # tag::durability[]
    collection.mutate_in('hotel_1368',
                         [SD.insert('username', 'jsmith')],
                         MutateInOptions(durability=ServerDurability(Durability.MAJORITY)))
    # end::durability[]
except CouchbaseException as ex:
    print('Need to have more than 1 node for durability')
    print(ex)

# tag::lookup_in_any_replica[]
try:    
    result = collection.lookup_in_any_replica('hotel_1368',
                                              [SD.get('country')])
    country = result.content_as[str](0)  # 'United Kingdom'
    print(f'Country={country}')
    print(f'Is result replica={result.is_replica}')
except PathNotFoundException as ex:
    print(('The version of the document on the server node '
           'that responded quickest did not have the requested '
           'field.'))
    print(f'Exception={ex}')
except DocumentUnretrievableException as ex:
    print('Document not present on any server node.')
    print(f'Exception={ex}')
# end::lookup_in_any_replica[]

# tag::lookup_in_all_replicas[]
result = collection.lookup_in_all_replicas('hotel_1368',
                                            [SD.get('country')])
for res in result:
    try:
        country = res.content_as[str](0)  # 'United Kingdom'
        print(f'Country={country}')
        print(f'Is result replica={res.is_replica}')
    except PathNotFoundException as ex:
        print(('The version of the document on one of the server nodes '
               'did not have the requested field.'))
        print(f'Exception={ex}')
# end::lookup_in_all_replicas[]

# tag::xattr_write[]
collection.mutate_in('hotel_1368',
                     [SD.upsert('audit.reviewed_by', 'jsmith', xattr=True, create_parents=True)])
# end::xattr_write[]

# tag::xattr_read[]
result = collection.lookup_in('hotel_1368',
                              [SD.get('audit.reviewed_by', xattr=True)])
reviewer = result.content_as[str](0)  # 'jsmith'
# end::xattr_read[]
