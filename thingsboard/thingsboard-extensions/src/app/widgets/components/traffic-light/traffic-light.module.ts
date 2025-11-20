///
/// Copyright © 2023 ThingsBoard, Inc.
///

import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SharedModule } from '@shared/public-api';
import { TrafficLightComponent } from './traffic-light.component';

@NgModule({
  declarations: [
    TrafficLightComponent
  ],
  imports: [
    CommonModule,
    SharedModule,
  ],
  exports: [
    TrafficLightComponent
  ]
})
export class TrafficLightModule {
}
