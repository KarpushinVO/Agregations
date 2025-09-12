import warnings
import pandas as pd

# Настройки по ошибкам
pd.options.mode.chained_assignment = None  # default='warn'
warnings.filterwarnings('ignore', category=UserWarning, module='openpyxl')

# Настройки отображения
pd.options.display.max_columns = None
pd.options.display.max_rows = None

# Главный источник данных
data = pd.read_excel(r'input_data/realtime_data.xlsx', sheet_name='ParamWells_0030',
                     header=3)

# Справочник по параметрам и скважинам
data_guide = pd.read_excel(r'input_data/realtime_data.xlsx',
                           sheet_name='ParamWells_0030', nrows=3).T

# Автоматическая сборка справочника параметров
current = ' '
for i, j in data_guide.iterrows():
    if pd.isna(j[0]):
        j[0] = current
    else:
        current = j[0]
data_guide = data_guide.iloc[2:].reset_index() \
    .rename(columns={0: 'Название параметра', 1: 'Скважины', 2: 'Код параметра'}).drop('index', axis=1)
data_guide['Скважины'] = data_guide['Скважины'].astype(str).str.upper().str.replace('.0', '')

data = data.drop(columns=['Unnamed: 0']).rename(columns={'Unnamed: 1': 'Date'})


def well_params(well_name):
    """Функция делает по-скважинно отдельные DataFrame'мы
    """
    well_name = str(well_name).upper()

    if 'Замерной сепаратор, итоговые давления' in str(
            data_guide.loc[data_guide['Скважины'] == well_name, 'Название параметра']):
        pass
    elif 'Сепаратор-1' in str(data_guide.loc[data_guide['Скважины'] == well_name, 'Название параметра']):
        pass

    else:

        params_list = ['Date']
        params_list_2 = ['Date']

        params_list_2.extend(list(data_guide.loc[(data_guide['Скважины'] == well_name)
                                                 & (data_guide[
                                                        'Название параметра'] != 'Замерной сепаратор, итоговые давления')
                                                 & (data_guide['Название параметра'] != 'Сепаратор-1')
                                                 & (data_guide[
                                                        'Название параметра'] != 'Номер скважины на замере'), 'Название параметра']))

        params_list.extend(list(data_guide.loc[(data_guide['Скважины'] == well_name)
                                               & (data_guide[
                                                      'Название параметра'] != 'Замерной сепаратор, итоговые давления')
                                               & (data_guide['Название параметра'] != 'Сепаратор-1')
                                               & (data_guide[
                                                      'Название параметра'] != 'Номер скважины на замере'), 'Код параметра']))

        data_temp = data[params_list]
        data_temp.columns = params_list_2
        data_temp['Скважина'] = well_name
        return data_temp


def deviation_check(df, parameter_name):
    """Возвращает DataFrame (Дата, иссл. Параметр) ,
    где в исследуемом параметре есть выбросы больше межквартального размаха"""

    quantile3 = df[parameter_name].quantile(.75)  # 3-й квартиль
    quantile1 = df[parameter_name].quantile(.25)  # 1-й квартиль
    IQR = quantile3 - quantile1  # Межквартильный размах

    return df.loc[df[parameter_name] > quantile3 + IQR * 1.5, ['Date', parameter_name]]


def deviation_check_all_params(df, well_name):
    """Возвращает DataFrame (Дата, иссл. Параметр) ,
    где в исследуемом параметре есть выбросы больше межквартального размаха"""
    dev_data = []
    for parameter_name in df:
        if df[parameter_name].dtype == 'float64' or df[parameter_name].dtype == 'int64':
            quantile3 = df[parameter_name].quantile(.75)
            quantile1 = df[parameter_name].quantile(.25)
            IQR = quantile3 - quantile1

            dev_data.append(df.loc[df[parameter_name] > quantile3 + IQR * 1.5, ['Date', parameter_name]])
    df_dev_data = pd.concat(dev_data)
    df_dev_data['Скважина'] = well_name
    return df_dev_data


# Сводный словарь по скважинам
well_dict = {i: well_params(i) for i in data_guide['Скважины'].unique()[:17]}

# Сводный DataFrame по всем скважинам
all_data = pd.concat([well_params(i) for i in data_guide['Скважины'].unique()])
all_data = all_data.sort_values(by='Date')
all_data = all_data.groupby('Скважина').last().reset_index().round(1)

# Сводный DataFrame по отклонениям всех скважин
deviation_data = pd.concat([deviation_check_all_params(well_dict[i], i) for i in well_dict])
deviation_data = deviation_data.sort_values(by='Date')
deviation_data = deviation_data.groupby('Скважина').last().reset_index().round(3)

# Список в который будет добавляться информация для tkinter'a
tk_data = []

# Добавляем информацию в список по отклонениям
for index, row in deviation_data.iterrows():
    tk_data.append(tuple(row))
