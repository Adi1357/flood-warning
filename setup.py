from setuptools import setup

setup(name='floodsystem',
      version='0.2',
      description='River levels and flood risk from live Environment Agency data',
      packages=['floodsystem'],
      install_requires=['haversine', 'matplotlib', 'numpy', 'python-dateutil', 'requests'])
